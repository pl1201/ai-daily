import httpx

from crawler.lessons import Source
from crawler.verify_sources import arxiv_id, check_arxiv, check_links
from tests.conftest import make_mock_client
from tests.routing import FIXTURES


def paper(title, pid, published=None):
    return Source(
        title=title, url=f"https://arxiv.org/abs/{pid}", kind="paper", published=published
    )


def arxiv_client():
    body = (FIXTURES / "arxiv.atom.xml").read_bytes()
    return make_mock_client(lambda r: httpx.Response(200, content=body))


def real_entries():
    from crawler.adapters import feed

    return [
        (
            e.id.rsplit("/abs/", 1)[-1].rsplit("v", 1)[0],
            feed.clean_title(e.title),
            feed.entry_datetime(e, None).date(),
        )
        for e in feed.parse((FIXTURES / "arxiv.atom.xml").read_bytes()).entries
    ]


def test_arxiv_id_extraction():
    assert arxiv_id("https://arxiv.org/abs/2210.17323") == "2210.17323"
    assert arxiv_id("https://arxiv.org/pdf/2210.17323v2") == "2210.17323"
    assert arxiv_id("https://example.org/2210.17323") is None


def test_matching_title_and_date_pass():
    pid, title, day = real_entries()[0]
    errors, n = check_arxiv({"lesson/a": [paper(title, pid, day)]}, arxiv_client())
    assert errors == [] and n == 1


def test_title_mismatch_is_caught():
    pid, _, day = real_entries()[0]
    errors, _ = check_arxiv(
        {"lesson/a": [paper("Một paper hoàn toàn khác về nấu ăn", pid, day)]}, arxiv_client()
    )
    assert len(errors) == 1 and "không phải" in errors[0]


def test_wrong_date_is_caught():
    from datetime import date

    pid, title, _ = real_entries()[0]
    errors, _ = check_arxiv({"lesson/a": [paper(title, pid, date(2020, 1, 1))]}, arxiv_client())
    assert len(errors) == 1 and "v1 đăng" in errors[0]


def test_nonexistent_id_is_caught():
    errors, _ = check_arxiv(
        {"lesson/a": [paper("Paper không có thật", "9999.99999")]}, arxiv_client()
    )
    assert len(errors) == 1 and "không tồn tại" in errors[0]


def test_non_papers_are_ignored():
    src = Source(title="Doc", url="https://arxiv.org/abs/2210.17323", kind="official")
    assert check_arxiv({"x": [src]}, arxiv_client()) == ([], 0)


def test_link_check_separates_dead_links_from_bot_blocks():
    codes = {"/dead": 404, "/gone": 410, "/blocked": 403, "/limited": 429, "/ok": 200}
    client = make_mock_client(lambda r: httpx.Response(codes[r.url.path]))
    urls = {f"https://x.test{p}": ["lesson/a"] for p in codes}
    errors, warnings = check_links(urls, client, sleep=lambda _s: None)
    assert sorted(e.split(" ")[0].rsplit("/", 1)[-1] for e in errors) == ["dead", "gone"]
    assert sorted(w.split(" ")[0].rsplit("/", 1)[-1] for w in warnings) == ["blocked", "limited"]


def test_arxiv_api_outage_is_a_warning_not_a_crash(monkeypatch, capsys):
    from crawler import verify_sources as vs

    src = Source(title="Doc", url="https://example.org/d", kind="official")
    pap = Source(title="Một paper thử", url="https://arxiv.org/abs/2210.17323", kind="paper")
    monkeypatch.setattr(vs, "collect", lambda: ({"lesson/a": [src, pap]}, {src.url: ["lesson/a"]}))
    monkeypatch.setattr(vs, "check_links", lambda urls, client, **kw: ([], []))

    def blocked(*a, **k):
        raise vs.http.FetchError("HTTP 403")

    monkeypatch.setattr(vs, "check_arxiv", blocked)
    assert vs.main() == 0  # không có lỗi thật: không làm đỏ workflow hằng tuần
    assert "KHÔNG kiểm chứng được paper arXiv" in capsys.readouterr().out


def test_khong_ket_noi_toi_worldquant_ke_ca_de_kiem_link():
    """ADR-0006: link tới WorldQuant không được GET; chỉ cảnh báo để người dùng tự mở."""
    import httpx

    from crawler.verify_sources import check_links

    def boom(request):
        raise AssertionError(f"không được gọi {request.url}")

    urls = {
        "https://www.worldquant.com/brain/": ["lesson"],
        "https://platform.worldquantbrain.com/x": ["lesson"],
    }
    with httpx.Client(transport=httpx.MockTransport(boom)) as client:
        errors, warnings = check_links(urls, client, sleep=lambda s: None)
    assert errors == [] and len(warnings) == 2 and all("ADR-0006" in w for w in warnings)
