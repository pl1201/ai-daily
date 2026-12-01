"""Liên kết kiến thức: gắn item với bài học/thuật ngữ có sẵn trong repo.

Luật khớp (đơn giản, dễ giải thích, không dùng mô hình):
- bài học: một tag của item trùng một tag của bài, hoặc tiêu đề item chứa tên thuật ngữ trong tag của bài
- thuật ngữ: tiêu đề hoặc tag của item chứa tên/alias của thuật ngữ (theo ranh giới từ)
Mỗi item tối đa 3 bài và 3 thuật ngữ, ưu tiên khớp nhiều nhất.
"""

from __future__ import annotations

import re
from collections import Counter

from crawler.lessons import Lesson, Term
from crawler.models import Item

MAX_LINKS = 3
# Thẻ quá chung: gần như bài nào cũng có, khớp vào chỉ tạo liên kết vô nghĩa.
GENERIC_TAGS = frozenset(
    {
        "llm",
        "llms",
        "ai",
        "ml",
        "machine-learning",
        "python",
        "model",
        "models",
        "open-source",
        "hacker-news",
        "has-code",
        "hf-daily-papers",
        "rust",
        "devops",
        "security",
        "inference",
    }
)


def _pattern(term: str) -> re.Pattern[str]:
    return re.compile(rf"(?<!\w){re.escape(term.lower())}(?!\w)")


def link(items: list[Item], lessons: list[Lesson], terms: list[Term]) -> None:
    lesson_tags = {
        lesson.slug: {t.lower() for t in lesson.meta.tags} - GENERIC_TAGS for lesson in lessons
    }
    term_patterns = {
        t.slug: [_pattern(name) for name in [t.meta.term, *t.meta.aliases]] for t in terms
    }
    for item in items:
        title = item.title.lower()
        tags = {t.lower() for t in item.tags}
        specific = tags - GENERIC_TAGS
        haystack = " ".join([title, *tags])

        hits_terms = [
            slug for slug, pats in term_patterns.items() if any(p.search(haystack) for p in pats)
        ]
        scores: Counter[str] = Counter()
        for slug, ltags in lesson_tags.items():
            scores[slug] += len(specific & ltags)
            scores[slug] += sum(1 for lt in ltags if _pattern(lt).search(title))
        ranked = [slug for slug, n in scores.most_common() if n > 0]

        item.related_lessons = ranked[:MAX_LINKS]
        item.related_terms = hits_terms[:MAX_LINKS]
