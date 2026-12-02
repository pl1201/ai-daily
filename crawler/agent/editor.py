"""Agent biên tập: viết "Sáng nay có gì" và "Vì sao đáng đọc", gắn bài học/thuật ngữ liên quan.

Nguyên tắc (docs/agent.md): chỉ dựa trên dữ liệu đã lấy được; output phải qua schema/agent_output.json;
sai schema hoặc lỗi gọi mô hình thì BỎ QUA và dùng tóm tắt mặc định, không bao giờ làm hỏng lần chạy.
Chốt chặn chống bịa: mọi con số trong output phải có trong dữ liệu đầu vào tương ứng; không URL; id/slug lạ bị loại.
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path

import jsonschema

from crawler.agent.providers import SCHEMA_PATH, Provider
from crawler.models import AgentInfo, DailyData, Item

log = logging.getLogger("crawler.agent")

PROMPT_VERSION = "editor_v1"
PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / f"{PROMPT_VERSION}.md"
MAX_ITEMS_FOR_AGENT = 12
_NUMBER = re.compile(r"\d[\d.,]*\d|\d")
_URL = re.compile(r"https?://|www\.", re.I)


@dataclass
class AgentResult:
    headline: list[str] | None = None
    why_read: dict[str, str] = field(default_factory=dict)
    lessons: dict[str, list[str]] = field(default_factory=dict)
    terms: dict[str, list[str]] = field(default_factory=dict)
    calls: int = 0
    dropped: list[str] = field(default_factory=list)  # lý do từng phần bị loại, để log/đánh giá

    @property
    def empty(self) -> bool:
        return not (self.headline or self.why_read or self.lessons or self.terms)


def _norm_number(token: str) -> str:
    return re.sub(r"[.,]", "", token)


def numbers_in(text: str) -> set[str]:
    return {_norm_number(m) for m in _NUMBER.findall(text)}


def item_text(item: Item) -> str:
    """Văn bản nguồn của một mục: mọi thứ mà agent được phép nhắc tới."""
    metrics = " ".join(str(v) for v in item.metrics.values())
    return f"{item.title} {item.summary} {item.source} {metrics} {' '.join(item.tags)}"


def select_items(day: DailyData, n: int = MAX_ITEMS_FOR_AGENT) -> list[Item]:
    pool = [
        *day.sections.dev_news,
        *day.sections.ai_news,
        *day.sections.repos,
        *day.sections.papers,
    ]
    return sorted(pool, key=lambda i: -i.score)[:n]


def build_prompt(
    items: list[Item], lessons: dict[str, str], terms: dict[str, str], max_items: int | None = None
) -> str:
    template = PROMPT_PATH.read_text(encoding="utf-8")

    def line(item: Item) -> str:
        metrics = ", ".join(f"{k}={v}" for k, v in item.metrics.items()) or "-"
        summary = item.summary.replace("\n", " ") or "-"
        return f"{item.id} | {item.source} | {item.title} | {summary} | {metrics}"

    return template.format(
        max_items=max_items or min(len(items), 8),
        lessons="\n".join(f"{s}: {t}" for s, t in lessons.items()) or "(chưa có)",
        terms="\n".join(f"{s}: {t}" for s, t in terms.items()) or "(chưa có)",
        items="\n".join(line(i) for i in items),
    )


def extract_json(raw: str) -> object:
    """Chịu được ```json ... ``` và văn bản thừa quanh JSON. Ném ValueError nếu không có JSON."""
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.I)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("không thấy đối tượng JSON")
    return json.loads(text[start : end + 1])


def validate_output(
    raw: str, items: list[Item], lesson_slugs: set[str], term_slugs: set[str]
) -> AgentResult | None:
    """None nếu sai schema/không phải JSON. Còn lại: giữ phần hợp lệ, loại từng phần vi phạm chốt chặn."""
    try:
        data = extract_json(raw)
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.validate(data, schema)
    except (ValueError, jsonschema.ValidationError) as exc:
        log.warning("output agent sai dạng, bỏ qua: %s", str(exc).splitlines()[0][:160])
        return None

    by_id = {i.id: i for i in items}
    all_numbers = set().union(*(numbers_in(item_text(i)) for i in items)) if items else set()
    result = AgentResult()

    headline = data["headline"]
    bad = next((h for h in headline if _URL.search(h) or not numbers_in(h) <= all_numbers), None)
    if bad is None:
        result.headline = [h.strip() for h in headline]
    else:
        result.dropped.append(f"headline: số/URL không có trong dữ liệu ({bad[:60]!r})")

    for entry in data["items"]:
        item = by_id.get(entry["id"])
        if item is None:
            result.dropped.append(f"id lạ: {entry['id']}")
            continue
        why = entry["why_read"].strip()
        if _URL.search(why) or not numbers_in(why) <= numbers_in(item_text(item)):
            result.dropped.append(f"why_read {item.id}: số/URL không có trong dữ liệu của mục")
        else:
            result.why_read[item.id] = why
        good_l = [s for s in entry.get("lessons", []) if s in lesson_slugs]
        good_t = [s for s in entry.get("terms", []) if s in term_slugs]
        if len(good_l) != len(entry.get("lessons", [])) or len(good_t) != len(
            entry.get("terms", [])
        ):
            result.dropped.append(f"slug lạ ở {item.id}")
        if good_l:
            result.lessons[item.id] = good_l
        if good_t:
            result.terms[item.id] = good_t
    return None if result.empty else result


def edit_items(
    items: list[Item],
    provider: Provider,
    lessons: dict[str, str],
    terms: dict[str, str],
    *,
    max_calls: int = 2,
    max_items: int | None = None,
) -> AgentResult | None:
    """Lõi gọi agent trên một danh sách mục. None nghĩa là dùng tóm tắt mặc định."""
    if provider.name == "none" or not items:
        return None
    prompt = build_prompt(items, lessons, terms, max_items)
    for call in range(1, max_calls + 1):
        try:
            raw = provider.complete(prompt)
        except Exception as exc:  # mọi lỗi mô hình/mạng đều không được làm hỏng lần chạy
            log.warning("gọi mô hình lỗi (lần %d): %s", call, exc)
            continue
        result = validate_output(raw, items, set(lessons), set(terms))
        if result is not None:
            result.calls = call
            return result
    return None


def edit(
    day: DailyData,
    provider: Provider,
    lessons: dict[str, str],
    terms: dict[str, str],
    *,
    max_calls: int = 2,
) -> AgentResult | None:
    """Gọi agent cho các mục nổi bật của một ngày."""
    return edit_items(select_items(day), provider, lessons, terms, max_calls=max_calls)


def apply(day: DailyData, result: AgentResult, provider: Provider) -> None:
    """Ghi kết quả vào dữ liệu ngày (chỉ các trường agent: headline, why_read, liên kết bổ sung)."""
    day.headline = result.headline
    everything = [
        *day.sections.dev_news,
        *day.sections.ai_news,
        *day.sections.repos,
        *day.sections.papers,
        *day.rising_repos,
    ]
    for item in everything:
        if item.id in result.why_read:
            item.why_read = result.why_read[item.id]
        for slug in result.lessons.get(item.id, []):
            if slug not in item.related_lessons:
                item.related_lessons.append(slug)
        for slug in result.terms.get(item.id, []):
            if slug not in item.related_terms:
                item.related_terms.append(slug)
        item.related_lessons, item.related_terms = item.related_lessons[:3], item.related_terms[:3]
    day.run.agent = AgentInfo(
        provider=provider.name,
        model=provider.model,
        prompt_version=PROMPT_VERSION,
        calls=result.calls,
    )


def carry_over(existing: DailyData | None, new: DailyData) -> bool:
    """Chạy lại cùng ngày (ví dụ cron trên Actions) không được xóa phần agent đã chạy local.

    Nếu bản cũ có agent mà bản mới không có thì chép headline, why_read và thông tin agent sang bản mới
    (theo id mục). Trả True nếu có chép.
    """
    if existing is None or existing.run.agent is None or new.run.agent is not None:
        return False
    old_why = {
        i.id: i.why_read
        for i in [
            *existing.sections.dev_news,
            *existing.sections.ai_news,
            *existing.sections.repos,
            *existing.sections.papers,
        ]
        if i.why_read
    }
    new.headline = existing.headline
    for item in [
        *new.sections.dev_news,
        *new.sections.ai_news,
        *new.sections.repos,
        *new.sections.papers,
        *new.rising_repos,
    ]:
        if item.id in old_why:
            item.why_read = old_why[item.id]
    new.run.agent = existing.run.agent
    return True
