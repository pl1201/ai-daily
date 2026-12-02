import json

import httpx
import pytest

from crawler import storage
from crawler.agent import editor
from crawler.agent.providers import (
    NoneProvider,
    OllamaProvider,
    Provider,
    ProviderError,
    make_provider,
)
from crawler.runner import build_adapters, load_content, run
from tests.conftest import NOW, make_mock_client
from tests.routing import make_handler


class FakeProvider(Provider):
    name = "fake"
    model = "fake-1"

    def __init__(self, *responses):
        self.responses, self.calls = list(responses), 0

    def complete(self, prompt):
        self.calls += 1
        self.last_prompt = prompt
        resp = self.responses[min(self.calls - 1, len(self.responses) - 1)]
        if isinstance(resp, Exception):
            raise resp
        return resp


@pytest.fixture
def content():
    c = load_content()
    assert c is not None and c.lessons  # dùng bài học thật trong repo
    return c


def make_day(config, interests, tmp_path, no_sleep, content, agent=None, **kw):
    return run(
        config,
        make_mock_client(make_handler()),
        tmp_path,
        interests,
        content=content,
        agent=agent,
        adapters=build_adapters(config, sleep=no_sleep),
        now=NOW,
        **kw,
    )


def catalogs(content):
    return (
        {lsn.slug: lsn.meta.title for lsn in content.lessons},
        {t.slug: t.meta.term for t in content.terms},
    )


def good_output(day, content, n=3):
    items = editor.select_items(day)[:n]
    lesson = content.lessons[0].slug
    term = content.terms[0].slug
    return json.dumps(
        {
            "headline": ["Dòng một", "Dòng hai", "Dòng ba"],
            "items": [
                {
                    "id": i.id,
                    "why_read": "Đáng đọc vì liên quan tới tối ưu suy luận.",
                    "lessons": [lesson],
                    "terms": [term],
                }
                for i in items
            ],
        },
        ensure_ascii=False,
    )


def test_valid_output_is_applied_and_recorded(config, interests, tmp_path, no_sleep, content):
    base = make_day(config, interests, tmp_path, no_sleep, content)
    provider = FakeProvider(good_output(base, content))
    day = make_day(config, interests, tmp_path, no_sleep, content, agent=provider)
    assert day.headline == ["Dòng một", "Dòng hai", "Dòng ba"]
    with_why = [i for i in storage.all_items(day) if i.why_read]
    assert len(with_why) == 3
    assert day.run.agent.provider == "fake" and day.run.agent.calls == 1
    assert day.run.agent.prompt_version == editor.PROMPT_VERSION
    storage.write_day(tmp_path / "out", day)  # vẫn qua JSON Schema của file ngày


def test_none_provider_changes_nothing(config, interests, tmp_path, no_sleep, content):
    day = make_day(config, interests, tmp_path, no_sleep, content, agent=NoneProvider())
    assert day.headline is None and day.run.agent is None
    assert not any(i.why_read for i in storage.all_items(day))


@pytest.mark.parametrize(
    "garbage",
    [
        "xin chào, tôi không biết JSON",
        "",
        "[1, 2, 3]",
        '{"headline": ["chỉ một dòng"], "items": []}',  # sai schema: cần đúng 3 dòng
        '{"headline": ["a","b","c"], "items": [{"id": "XYZ", "why_read": "x"}]}',  # id sai dạng
        '{"headline": ["a","b","c"], "items": [], "extra": 1}',  # thừa trường
        '{"headline": ["' + "x" * 200 + '","b","c"], "items": []}',  # dòng quá dài
    ],
)
def test_bad_output_falls_back_to_default_summaries(
    config, interests, tmp_path, no_sleep, content, garbage
):
    day = make_day(config, interests, tmp_path, no_sleep, content, agent=FakeProvider(garbage))
    assert day.headline is None and day.run.agent is None
    assert not any(i.why_read for i in storage.all_items(day))
    assert day.sections.dev_news  # phần còn lại của bản tin không bị ảnh hưởng


def test_provider_exception_is_retried_then_swallowed(
    config, interests, tmp_path, no_sleep, content
):
    provider = FakeProvider(ProviderError("down"), RuntimeError("boom"))
    day = make_day(config, interests, tmp_path, no_sleep, content, agent=provider)
    assert provider.calls == 2 and day.run.agent is None and day.headline is None


def test_retry_succeeds_on_second_call(config, interests, tmp_path, no_sleep, content):
    base = make_day(config, interests, tmp_path, no_sleep, content)
    provider = FakeProvider("không phải JSON", good_output(base, content))
    day = make_day(config, interests, tmp_path, no_sleep, content, agent=provider)
    assert day.run.agent.calls == 2 and day.headline


def test_call_limit_is_respected(config, interests, tmp_path, no_sleep, content):
    provider = FakeProvider("rác")
    make_day(config, interests, tmp_path, no_sleep, content, agent=provider, agent_max_calls=1)
    assert provider.calls == 1


def test_unknown_ids_and_slugs_are_dropped(config, interests, tmp_path, no_sleep, content):
    base = make_day(config, interests, tmp_path, no_sleep, content)
    real = editor.select_items(base)[0]
    out = json.dumps(
        {
            "headline": ["a", "b", "c"],
            "items": [
                {"id": "0" * 12, "why_read": "mục không tồn tại"},
                {
                    "id": real.id,
                    "why_read": "Mục thật.",
                    "lessons": ["khong/co-that"],
                    "terms": ["bia-ra"],
                },
            ],
        }
    )
    lessons, terms = catalogs(content)
    result = editor.validate_output(out, editor.select_items(base), set(lessons), set(terms))
    assert result.why_read == {real.id: "Mục thật."}
    assert real.id not in result.lessons and real.id not in result.terms
    assert any("id lạ" in d for d in result.dropped) and any("slug lạ" in d for d in result.dropped)


def test_fabricated_numbers_are_rejected_but_real_ones_allowed(content):
    from datetime import UTC, datetime

    from crawler.models import Item

    item = Item(
        id="a" * 12,
        title="Model X reaches 91 on MMLU",
        url="https://a.test/x",
        source="hackernews",
        category="dev_news",
        published_at=datetime(2026, 12, 1, tzinfo=UTC),
        metrics={"points": 523},
    )
    other = item.model_copy(update={"id": "b" * 12, "title": "Một tin khác không có số"})
    out = json.dumps(
        {
            "headline": ["Điểm 91 là kỷ lục", "b", "c"],
            "items": [
                {"id": item.id, "why_read": "Đạt 91 điểm và 523 điểm trên HN."},  # số có thật
                {"id": other.id, "why_read": "Tăng 40% so với năm trước."},  # số bịa
            ],
        },
        ensure_ascii=False,
    )
    r = editor.validate_output(out, [item, other], set(), set())
    assert r.why_read == {item.id: "Đạt 91 điểm và 523 điểm trên HN."}
    assert r.headline == ["Điểm 91 là kỷ lục", "b", "c"]
    assert any("số/URL" in d for d in r.dropped)

    bad_headline = json.dumps(
        {"headline": ["Tăng 77%", "b", "c"], "items": [{"id": item.id, "why_read": "Hay."}]}
    )
    r2 = editor.validate_output(bad_headline, [item], set(), set())
    assert r2.headline is None and r2.why_read == {item.id: "Hay."}


def test_urls_in_output_are_rejected(content):
    from datetime import UTC, datetime

    from crawler.models import Item

    item = Item(
        id="c" * 12,
        title="Một bài",
        url="https://a.test/x",
        source="rss:x",
        category="ai_news",
        published_at=datetime(2026, 12, 1, tzinfo=UTC),
    )
    out = json.dumps(
        {
            "headline": ["a", "b", "c"],
            "items": [{"id": item.id, "why_read": "Xem https://evil.test ngay"}],
        }
    )
    r = editor.validate_output(out, [item], set(), set())
    assert r.why_read == {} and r.headline == ["a", "b", "c"]


def test_json_in_code_fence_and_with_chatter_is_accepted():
    assert editor.extract_json('```json\n{"a": 1}\n```') == {"a": 1}
    assert editor.extract_json('Đây là kết quả:\n{"a": {"b": 2}}\nHết.') == {"a": {"b": 2}}
    with pytest.raises(ValueError):
        editor.extract_json("không có gì")


def test_prompt_contains_rules_ids_and_catalogs(config, interests, tmp_path, no_sleep, content):
    base = make_day(config, interests, tmp_path, no_sleep, content)
    lessons, terms = catalogs(content)
    items = editor.select_items(base)
    prompt = editor.build_prompt(items, lessons, terms)
    assert "Không bịa" in prompt and "JSON" in prompt
    assert all(i.id in prompt for i in items)
    assert content.lessons[0].slug in prompt and content.terms[0].slug in prompt


def test_carry_over_keeps_local_agent_output_on_same_day_rerun(
    config, interests, tmp_path, no_sleep, content
):
    base = make_day(config, interests, tmp_path, no_sleep, content)
    with_agent = make_day(
        config,
        interests,
        tmp_path,
        no_sleep,
        content,
        agent=FakeProvider(good_output(base, content)),
    )
    storage.write_day(tmp_path, with_agent)

    cron_rerun = make_day(config, interests, tmp_path, no_sleep, content)  # Actions: không có agent
    assert cron_rerun.headline is None
    assert editor.carry_over(storage.load_day(tmp_path, cron_rerun.date), cron_rerun) is True
    assert cron_rerun.headline == with_agent.headline
    assert cron_rerun.run.agent == with_agent.run.agent
    assert sum(1 for i in storage.all_items(cron_rerun) if i.why_read) == 3


def test_carry_over_noops(config, interests, tmp_path, no_sleep, content):
    day = make_day(config, interests, tmp_path, no_sleep, content)
    assert editor.carry_over(None, day) is False
    assert editor.carry_over(day, day) is False  # bản cũ không có agent


# ------------------------------------------------------------------- providers


def ollama(handler, **kw):
    return OllamaProvider(
        "http://ollama.test:11434/", "tiny-model", client=make_mock_client(handler), **kw
    )


def test_ollama_sends_documented_payload_and_returns_response():
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"response": '{"ok": true}', "done": True})

    assert ollama(handler).complete("xin chào") == '{"ok": true}'
    assert seen["url"] == "http://ollama.test:11434/api/generate"
    body = seen["body"]
    assert (
        body["model"] == "tiny-model" and body["stream"] is False and body["prompt"] == "xin chào"
    )
    assert body["format"]["required"] == ["headline", "items"]  # JSON schema làm format


def test_ollama_falls_back_to_json_mode_when_schema_rejected():
    formats = []

    def handler(request):
        fmt = json.loads(request.content)["format"]
        formats.append("schema" if isinstance(fmt, dict) else fmt)
        if isinstance(fmt, dict):
            return httpx.Response(400, text="invalid format")
        return httpx.Response(200, json={"response": "{}"})

    assert ollama(handler).complete("x") == "{}"
    assert formats == ["schema", "json"]


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(500, text="oops"),
        httpx.Response(200, json={"nope": 1}),
        httpx.Response(200, json={"response": "  "}),
        httpx.Response(200, text="không phải json"),
    ],
)
def test_ollama_errors_become_provider_error(response):
    with pytest.raises(ProviderError):
        ollama(lambda r: response).complete("x")


def test_ollama_unreachable_is_provider_error():
    def handler(request):
        raise httpx.ConnectError("refused", request=request)

    with pytest.raises(ProviderError, match="ConnectError"):
        ollama(handler).complete("x")


def test_make_provider_configuration():
    assert make_provider({}).name == "none"
    assert make_provider({"AGENT_PROVIDER": "NONE"}).name == "none"
    p = make_provider(
        {"AGENT_PROVIDER": "ollama", "OLLAMA_MODEL": "m", "OLLAMA_HOST": "http://h:1"}
    )
    assert isinstance(p, OllamaProvider) and p.model == "m" and p.host == "http://h:1"
    with pytest.raises(ProviderError, match="OLLAMA_MODEL"):
        make_provider({"AGENT_PROVIDER": "ollama"})
    with pytest.raises(ProviderError, match="không hợp lệ"):
        make_provider({"AGENT_PROVIDER": "github-models"})  # đã ngừng, không được hỗ trợ


# ----------------------------------------------------------------- đánh giá


def test_eval_run_writes_outputs_and_label_template_then_scores(tmp_path, monkeypatch):
    from crawler.agent import evaluate

    monkeypatch.setattr(evaluate, "EVAL_DIR", tmp_path)
    items_path = tmp_path / "items.json"
    evaluate.prepare(__import__("pathlib").Path("tests/sample-data"), out=items_path)
    items = evaluate.load_items(items_path)
    assert len(items) == 20 and len({i.id for i in items}) == 20

    reply = json.dumps(
        {
            "headline": ["a", "b", "c"],
            "items": [{"id": i.id, "why_read": "Đáng đọc."} for i in items[:5]],
        }
    )
    out = evaluate.run_eval(items_path, provider=FakeProvider(reply))
    record = json.loads(out.read_text(encoding="utf-8"))
    assert record["output_usable"] and sum(1 for i in record["items"] if i["why_read"]) == 5

    labels_path = tmp_path / "labels" / out.name
    labels = json.loads(labels_path.read_text(encoding="utf-8"))
    assert set(labels) == {i.id for i in items} and all(
        v["dung_y"] is None for v in labels.values()
    )

    r0 = evaluate.score(out)
    assert r0["graded"] == 0 and r0["pass_rate"] is None  # chưa chấm thì không báo tỉ lệ

    ids = [i["id"] for i in record["items"][:4]]
    for k, pid in enumerate(ids):
        labels[pid] = {"dung_y": True, "khong_bia": k != 3, "co_ich": True, "ghi_chu": ""}
    labels_path.write_text(json.dumps(labels), encoding="utf-8")
    r1 = evaluate.score(out)
    assert (r1["graded"], r1["passed"]) == (4, 3) and r1["pass_rate"] == 0.75
    assert r1["per_label"]["khong_bia"] == 0.75 and r1["coverage"] == "5/20"


def test_eval_run_refuses_none_provider(tmp_path, monkeypatch):
    from crawler.agent import evaluate

    monkeypatch.setattr(evaluate, "EVAL_DIR", tmp_path)
    assert evaluate.run_eval(tmp_path / "items.json", provider=NoneProvider()) is None


def test_committed_eval_set_is_valid():
    from crawler.agent import evaluate

    items = evaluate.load_items()
    assert len(items) == 20
    assert {i.category for i in items} == {"dev_news", "ai_news", "repo", "paper"}
