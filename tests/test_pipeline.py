from datetime import timedelta

from crawler.models import Item
from crawler.pipeline.dedupe import dedupe, similar_titles, title_tokens
from crawler.pipeline.rank import keyword_weight, rank
from crawler.util import make_id, normalize_url, short_summary
from tests.conftest import NOW


def item(url, source="hackernews", category="dev_news", title=None, age_h=0.0, **metrics):
    return Item(
        id=make_id(url),
        title=title or f"t {url}",
        url=url,
        source=source,
        category=category,
        published_at=NOW - timedelta(hours=age_h),
        metrics=metrics,
    )


# ------------------------------------------------------------------ url, summary


def test_normalize_url_strips_tracking_and_noise():
    assert (
        normalize_url("HTTPS://www.Example.com/a/?utm_source=x&id=1#frag")
        == "https://example.com/a?id=1"
    )
    assert make_id("https://example.com/a/") == make_id("https://www.example.com/a?utm_medium=z")


def test_short_summary_limits_sentences_and_strips_html():
    assert short_summary("<p>Một câu. Hai câu! Ba câu.</p>") == "Một câu. Hai câu!"
    assert short_summary(None) == ""
    assert len(short_summary("x" * 1000)) <= 300


# ------------------------------------------------------------------------ dedupe


def test_hn_post_pointing_to_github_repo_merges_into_github_item():
    hn = item("https://github.com/o/r", source="hackernews", points=300, comments=40)
    gh = item("https://www.github.com/o/r/", source="github", category="repo", stars=900)
    gh.tags = ["llm"]
    out = dedupe([hn, gh])
    assert len(out) == 1
    assert out[0].source == "github" and out[0].also_on == ["hackernews"]
    assert out[0].metrics["hackernews_points"] == 300 and out[0].metrics["stars"] == 900


def test_paper_on_arxiv_and_hf_keeps_hf_with_upvotes():
    arxiv = item("https://arxiv.org/abs/2611.1", source="arxiv", category="paper")
    arxiv.summary = "abstract"
    hf = item("https://arxiv.org/abs/2611.1", source="hf_papers", category="paper", upvotes=12)
    out = dedupe([arxiv, hf])
    assert len(out) == 1 and out[0].source == "hf_papers"
    assert out[0].also_on == ["arxiv"] and out[0].metrics["upvotes"] == 12
    assert out[0].summary == "abstract"  # lấy tóm tắt của bản bị gộp khi bản giữ lại trống


def test_same_story_with_different_urls_merges_by_title():
    a = item("https://a.test/x", title="Show HN: Speculative decoding for tiny models, explained")
    b = item(
        "https://b.test/y",
        source="lobsters",
        title="Speculative decoding for tiny models, explained",
    )
    out = dedupe([a, b])
    assert len(out) == 1 and out[0].also_on == ["lobsters"]


def test_short_or_different_titles_do_not_merge():
    assert not similar_titles(title_tokens("Show HN: Foo"), title_tokens("Foo"))
    assert (
        len(
            dedupe(
                [
                    item("https://a.test/1", title="Rust 2.0 released today for everyone"),
                    item("https://a.test/2", title="Python 4.0 released today for everyone"),
                ]
            )
        )
        == 2
    )


def test_same_title_in_different_categories_is_kept():
    title = "Attention is all you need and more"
    paper = item("https://arxiv.org/abs/1", source="arxiv", category="paper", title=title)
    news = item("https://blog.test/a", category="ai_news", title=title)
    assert len(dedupe([paper, news])) == 2


# -------------------------------------------------------------------------- rank


def test_rank_hand_computed_example(interests):
    """Ví dụ trong docs/ranking.md. HN, 100 điểm (tốt nhất 1000), 6 giờ tuổi, khớp từ khóa mạnh.

    s_src   = 100 * ln(101) / ln(1001) = 66.80
    s_fresh = 100 * 0.5 ** (6 / 12)   = 70.71
    s_kw    = tiêu đề khớp 'speculative decoding' (3) + 'inference' (3) >= cap 3 -> 100
    điểm    = 0.45*66.80 + 0.25*70.71 + 0.30*100 = 77.74 -> 77.7
    """
    target = item(
        "https://a.test/1", title="Speculative decoding speeds up inference", age_h=6, points=100
    )
    top = item("https://a.test/2", title="Speculative decoding wins", age_h=6, points=1000)
    rank([target, top], 15, interests, NOW)
    assert target.score == 77.7
    assert top.score > target.score


def test_off_topic_item_is_penalised(interests):
    on = item("https://a.test/1", title="New LLM inference engine", age_h=3, points=200)
    off = item("https://a.test/2", title="Best Buy puts discs back on shelves", age_h=3, points=200)
    rank([on, off], 15, interests, NOW)
    assert keyword_weight(off, interests) == 0
    assert on.score > off.score
    # cùng điểm nguồn và độ mới: off = 0.6 * (0.45*100 + 0.25*fresh + 0)
    fresh = 100 * 0.5 ** (3 / 12)
    assert off.score == round(0.6 * (0.45 * 100 + 0.25 * fresh), 1)


def test_title_match_counts_more_than_body_match(interests):
    in_title = item("https://a.test/1", title="Quantization in practice")
    in_body = item("https://a.test/2", title="Shrinking models in practice")
    in_body.summary = "We study quantization of weights."
    assert keyword_weight(in_title, interests) == 3
    # 'quantization' ở phần tóm tắt: 3/2; 'models' ở tiêu đề: 1
    assert keyword_weight(in_body, interests) == 1.5 + 1


def test_keyword_match_respects_word_boundaries(interests):
    assert keyword_weight(item("https://a.test/1", title="Paragraphs and grammar"), interests) == 0
    assert (
        keyword_weight(item("https://a.test/2", title="Running llama.cpp on CPU"), interests) == 3
    )


def test_freshness_decays_by_half_life(interests):
    fresh = item("https://a.test/1", category="repo", source="github", age_h=0, stars=10)
    old = item("https://a.test/2", category="repo", source="github", age_h=72, stars=10)
    rank([fresh, old], 15, interests, NOW)
    assert fresh.score > old.score


def test_cross_source_bonus(interests):
    top = item("https://a.test/0", title="Unrelated topic", points=10000)  # tránh chạm trần 100
    solo = item("https://a.test/1", title="LLM agents", age_h=24, points=100)
    both = item("https://a.test/2", title="LLM agents", age_h=24, points=100)
    both.also_on = ["lobsters"]
    rank([top, solo, both], 15, interests, NOW)
    assert both.score > solo.score


def test_sources_without_metrics_get_neutral_score(interests):
    blog = item("https://a.test/1", source="rss:x", category="ai_news", title="LLM agents")
    rank([blog], 15, interests, NOW)
    assert blog.score == round(0.45 * 50 + 0.25 * 100 + 0.30 * 100, 1)


def test_rank_limits_items_per_section_and_routes_by_category(interests):
    items = [item(f"https://a.test/{i}", points=i + 1) for i in range(20)]
    items.append(item("https://github.com/o/r", source="github", category="repo", stars=5))
    sections = rank(items, 15, interests, NOW)
    assert len(sections.dev_news) == 15 and len(sections.repos) == 1
    scores = [i.score for i in sections.dev_news]
    assert scores == sorted(scores, reverse=True)


def test_max_per_source_keeps_the_quant_section_diverse(interests):
    from datetime import timedelta

    from crawler.models import Item
    from crawler.pipeline.rank import rank
    from tests.conftest import NOW

    def item(i: int, source: str, score_boost: int) -> Item:
        return Item(
            id=f"{i:012x}",
            title=f"quant backtest alpha study {i}",
            url=f"https://example.org/{source}/{i}",
            source=source,
            category="quant",
            published_at=NOW - timedelta(hours=i) - timedelta(hours=score_boost),
        )

    items = [item(i, "arxiv_quant", 0) for i in range(12)] + [
        item(100 + i, "github_quant", 48) for i in range(3)
    ]
    sections = rank(items, 15, interests, NOW)
    by_source: dict[str, int] = {}
    for it in sections.quant:
        by_source[it.source] = by_source.get(it.source, 0) + 1
    assert by_source == {"arxiv_quant": 5, "github_quant": 3}, (
        "mỗi nguồn tối đa 5, nguồn ít mục vẫn hiện hết"
    )
    assert not sections.papers and not sections.repos
