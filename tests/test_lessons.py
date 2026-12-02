import json
import os
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from crawler.lessons import (
    REQUIRED_HEADINGS,
    LintError,
    headings,
    load_all,
    load_lesson,
    schedule,
)
from crawler.models import Item
from crawler.pipeline.link import link
from tests.conftest import NOW

GOLDEN = Path(__file__).parent / "golden" / "schedule.json"

SOURCES = """
sources:
  - {title: "Tài liệu chính thức", url: "https://example.org/docs", kind: official}
  - {title: "Paper mới", url: "https://arxiv.org/abs/2611.00001", kind: paper, published: 2026-11-01}
  - {title: "Paper cũ hơn", url: "https://arxiv.org/abs/2201.00001", kind: paper, published: 2022-01-03}
"""
QUIZ = """
quiz:
""" + "".join(
    f"""  - q: "Câu hỏi số {i} có đủ dài để hợp lệ không?"
    options: ["đáp án A", "đáp án B", "đáp án C"]
    answer: 1
    explain: "Giải thích đủ dài để vượt qua kiểm tra độ dài tối thiểu."
"""
    for i in range(3)
)
BODY = "".join(f"\n## {h}\n\nNội dung.\n" for h in REQUIRED_HEADINGS)


def write_lesson(
    root: Path,
    track="mlops",
    name="bai-a",
    *,
    order=1,
    prereq="[]",
    extra="",
    status="draft",
    sources=SOURCES,
    quiz=QUIZ,
    body=BODY,
    meta_track=None,
) -> Path:
    path = root / track / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"""---
title: "Bài học thử nghiệm {name}"
track: {meta_track or track}
order: {order}
level: intermediate
prerequisites: {prereq}
est_minutes: 8
tags: [kv-cache, inference]
{sources}{quiz}status: {status}
last_verified: null
{extra}---
{body}""",
        encoding="utf-8",
    )
    return path


def write_term(root: Path, slug="kv-cache", related="[]") -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / f"{slug}.md").write_text(
        f"""---
term: KV cache
aliases: [key-value cache]
definition: "Bộ nhớ đệm lưu key và value của các token đã xử lý để không tính lại."
tags: [inference]
sources:
  - {{title: "Tài liệu", url: "https://example.org/kv", kind: official}}
related_lessons: {related}
---
Giải thích thêm.
""",
        encoding="utf-8",
    )


@pytest.fixture
def dirs(tmp_path):
    return tmp_path / "lessons", tmp_path / "glossary"


def test_valid_lesson_loads(dirs):
    lessons, glossary = dirs
    write_lesson(lessons)
    write_term(glossary, related="[mlops/bai-a]")
    ls, ts = load_all(lessons, glossary)
    assert [lesson.slug for lesson in ls] == ["mlops/bai-a"]
    assert ts[0].meta.term == "KV cache"


def test_headings_ignore_code_blocks():
    body = "## A\n```\n## không phải mục\n```\n## B\n"
    assert headings(body) == ["A", "B"]


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        (
            {
                "sources": "sources:\n  - {title: 'Chỉ paper', url: 'https://arxiv.org/abs/2611.1', kind: paper, published: 2026-11-01}\n"
            },
            "official",
        ),
        (
            {
                "sources": "sources:\n  - {title: 'Doc', url: 'https://a.org', kind: official}\n  - {title: 'Paper', url: 'https://arxiv.org/abs/1', kind: paper}\n"
            },
            "published",
        ),
        (
            {"sources": "sources:\n  - {title: 'Doc', url: 'http://a.org', kind: official}\n"},
            "https",
        ),
        ({"sources": "sources: []\n"}, "at least 1"),
        ({"quiz": QUIZ.replace("answer: 1", "answer: 7", 1)}, "answer=7"),
        ({"quiz": QUIZ.rsplit("  - q:", 1)[0]}, "at least 3"),
        ({"status": "reviewed"}, "last_verified"),
        ({"body": BODY.replace("## Trực giác", "## Linh tinh")}, "đúng thứ tự"),
        ({"body": "\n".join(BODY.split("\n## ")[:3])}, "đúng thứ tự"),
        ({"meta_track": "devops-sre"}, "không khớp thư mục"),
        ({"extra": "unknown_field: 1\n"}, "unknown_field"),
    ],
)
def test_lint_rejects_bad_lessons(dirs, kwargs, message):
    lessons, glossary = dirs
    write_lesson(lessons, **kwargs)
    with pytest.raises(LintError, match=message):
        load_all(lessons, glossary)


def test_duplicate_options_rejected(dirs):
    lessons, glossary = dirs
    write_lesson(lessons, quiz=QUIZ.replace('"đáp án B"', '"đáp án A"', 1))
    with pytest.raises(LintError, match="trùng"):
        load_all(lessons, glossary)


def test_cross_checks_prerequisites_order_and_cycles(dirs):
    lessons, glossary = dirs
    write_lesson(lessons, name="a", order=1, prereq="[mlops/khong-co]")
    with pytest.raises(LintError, match="không tồn tại"):
        load_all(lessons, glossary)

    write_lesson(lessons, name="a", order=1, prereq="[mlops/b]")
    write_lesson(lessons, name="b", order=1, prereq="[mlops/a]")
    with pytest.raises(LintError) as err:
        load_all(lessons, glossary)
    assert "trùng order" in str(err.value) and "vòng lặp prerequisite" in str(err.value)


def test_reports_all_errors_at_once(dirs):
    lessons, glossary = dirs
    write_lesson(lessons, name="a", status="reviewed")
    write_lesson(lessons, name="b", order=2, meta_track="devops-sre")
    with pytest.raises(LintError) as err:
        load_all(lessons, glossary)
    assert str(err.value).count("\n") >= 1


def test_glossary_links_must_resolve(dirs):
    lessons, glossary = dirs
    write_lesson(lessons, body=BODY.replace("Nội dung.", "Xem [KV cache](/glossary/kv-cache).", 1))
    with pytest.raises(LintError, match="kv-cache"):
        load_all(lessons, glossary)
    write_term(glossary)
    assert load_all(lessons, glossary)  # có thuật ngữ thì qua


def test_term_related_lessons_must_exist(dirs):
    lessons, glossary = dirs
    write_term(glossary, related="[mlops/ma]")
    with pytest.raises(LintError, match="related_lesson"):
        load_all(lessons, glossary)


def test_load_lesson_requires_front_matter(dirs):
    lessons, _ = dirs
    path = lessons / "mlops" / "x.md"
    path.parent.mkdir(parents=True)
    path.write_text("không có front matter", encoding="utf-8")
    with pytest.raises(LintError, match="front-matter"):
        load_lesson(path, lessons)


def test_real_repo_content_lints_clean():
    """Mọi bài và thuật ngữ đang có trong repo phải qua lint (CI chặn merge nếu không)."""
    lessons, terms = load_all()
    for lesson in lessons:
        papers = [s.published for s in lesson.meta.sources if s.kind == "paper"]
        assert papers == sorted(papers, reverse=True), (
            f"{lesson.slug}: paper phải xếp mới nhất trước"
        )


# ------------------------------------------------------------------------- schedule


def fake_lessons():
    counts = {
        "ai-ml-foundations": 3,
        "llm-engineering": 2,
        "evaluation-stats": 1,
        "inference-optimization": 4,
        "mlops": 2,
        "devops-sre": 3,
    }
    return [
        SimpleNamespace(slug=f"{track}/b{i}", meta=SimpleNamespace(track=track, order=i))
        for track, n in counts.items()
        for i in range(n, 0, -1)  # cố ý đảo thứ tự để kiểm tra việc sắp theo `order`
    ]


def golden_cases():
    lessons = fake_lessons()
    track_sets = [
        None,
        ["mlops"],
        ["mlops", "devops-sre"],
        ["linux-networking"],
        ["llm-engineering", "inference-optimization", "evaluation-stats"],
    ]
    start = date(2026, 11, 28)
    return [
        {
            "date": (start + timedelta(days=d)).isoformat(),
            "tracks": tr,
            "expect": schedule(lessons, start + timedelta(days=d), tr),
        }
        for tr in track_sets
        for d in range(12)
    ]


def test_schedule_matches_golden_file_shared_with_typescript():
    payload = {
        "lessons": [
            {"slug": lsn.slug, "track": lsn.meta.track, "order": lsn.meta.order}
            for lsn in fake_lessons()
        ],
        "cases": golden_cases(),
    }
    if os.environ.get("UPDATE_GOLDEN"):
        GOLDEN.parent.mkdir(exist_ok=True)
        GOLDEN.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    assert json.loads(GOLDEN.read_text(encoding="utf-8")) == payload


def test_schedule_rotates_tracks_then_walks_lessons_in_order():
    lessons = fake_lessons()
    picks = [schedule(lessons, date(2026, 1, 1) + timedelta(days=i)) for i in range(12)]
    # 6 track có bài: ngày 0..5 mỗi track một bài đầu (order=1), ngày 6..11 bài thứ hai
    assert picks[:6] == [
        f"{t}/b1"
        for t in (
            "ai-ml-foundations",
            "llm-engineering",
            "evaluation-stats",
            "inference-optimization",
            "mlops",
            "devops-sre",
        )
    ]
    assert picks[6] == "ai-ml-foundations/b2" and picks[7] == "llm-engineering/b2"
    assert picks[8] == "evaluation-stats/b1"  # track chỉ có 1 bài thì quay vòng


def test_schedule_without_lessons_is_none():
    assert schedule([], date(2026, 12, 1)) is None


# ---------------------------------------------------------------------------- link


def test_link_attaches_lessons_and_terms(dirs):
    lessons, glossary = dirs
    write_lesson(lessons)
    write_term(glossary)
    ls, ts = load_all(lessons, glossary)
    hit = Item(
        id="a" * 12,
        title="New KV cache tricks for inference",
        url="https://a.test/1",
        source="rss:x",
        category="ai_news",
        published_at=NOW,
        tags=["kv-cache"],
    )
    miss = Item(
        id="b" * 12,
        title="Cooking recipes",
        url="https://a.test/2",
        source="rss:x",
        category="ai_news",
        published_at=NOW,
        tags=["food"],
    )
    link([hit, miss], ls, ts)
    assert hit.related_lessons == ["mlops/bai-a"] and hit.related_terms == ["kv-cache"]
    assert miss.related_lessons == [] and miss.related_terms == []


def test_link_ignores_generic_tags(dirs):
    lessons, glossary = dirs
    write_lesson(lessons)  # có tag chung "inference" và tag riêng "kv-cache"
    ls, ts = load_all(lessons, glossary)
    generic_only = Item(
        id="c" * 12,
        title="Some unrelated post",
        url="https://a.test/3",
        source="rss:x",
        category="ai_news",
        published_at=NOW,
        tags=["llm", "inference", "python"],
    )
    link([generic_only], ls, ts)
    assert generic_only.related_lessons == []


def test_bai_quant_khong_bao_gio_vao_lich_hang_ngay():
    """ADR-0006: track quant-* có bài học nhưng lịch xoay vòng chỉ dùng 7 track AI/vận hành."""
    from crawler.lessons import ALL_TRACKS, QUANT_TRACKS, TRACKS

    lessons, _ = load_all()
    quant = [lsn for lsn in lessons if lsn.meta.track in QUANT_TRACKS]
    assert {lsn.meta.track for lsn in quant} == set(QUANT_TRACKS), (
        "mỗi track quant có ít nhất 1 bài"
    )
    assert all(lsn.meta.domain == "quant" for lsn in quant)
    assert all(lsn.meta.status == "draft" for lsn in quant)
    assert ALL_TRACKS == (*TRACKS, *QUANT_TRACKS)
    start = date(2026, 1, 1)
    picked = {schedule(lessons, start + timedelta(days=i)) for i in range(400)}
    assert picked and not any(slug.startswith("quant-") for slug in picked)
    # Dù người dùng ưu tiên một track quant, lịch cũng không chọn nó.
    assert schedule(lessons, start, ["quant-probability"]) is None


def test_bai_brain_khong_chua_noi_dung_dac_thu_cua_brain():
    """Bài BRAIN là khung trống: nguồn đánh dấu chưa đọc và có các khung 'chưa điền'."""
    lessons, _ = load_all()
    brain = next(lsn for lsn in lessons if lsn.meta.track == "quant-brain")
    assert "không đọc" in brain.body.lower() and brain.body.count("chưa điền") >= 3
    assert all("worldquant" in s.url or s.kind != "official" for s in brain.meta.sources)
