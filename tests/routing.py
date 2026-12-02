"""Bộ định tuyến request -> fixture, dùng chung cho test và `make sample` (không đi ra mạng)."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

import httpx

FIXTURES = Path(__file__).parent / "fixtures"
EMPTY_RSS = '<?xml version="1.0"?><rss version="2.0"><channel><title>x</title></channel></rss>'

# host (+ tiền tố path) -> (file fixture, content-type)
ROUTES: dict[str, tuple[str, str]] = {
    "hn.algolia.com": ("hn_algolia.json", "application/json"),
    "api.github.com": ("github_search.json", "application/json"),
    "lobste.rs": ("lobsters.rss.xml", "application/rss+xml"),
    "dev.to": ("devto.json", "application/json"),
    "export.arxiv.org": ("arxiv.atom.xml", "application/atom+xml"),
    "rss.arxiv.org/atom/q-fin": ("arxiv_qfin_feed.atom.xml", "application/atom+xml"),
    "rss.arxiv.org": ("arxiv_feed.atom.xml", "application/atom+xml"),
    "huggingface.co/api/daily_papers": ("hf_daily_papers.json", "application/json"),
    "huggingface.co/blog": ("rss_hf_blog.xml", "application/rss+xml"),
    "openai.com": ("rss_openai.xml", "application/rss+xml"),
    "developer.nvidia.com": ("atom_nvidia.xml", "application/atom+xml"),
    "quantocracy.com": ("rss_quantocracy.xml", "application/rss+xml"),
    "quantpedia.com": ("rss_quantpedia.xml", "application/rss+xml"),
    "blog.quantinsti.com": ("rss_quantinsti.xml", "application/rss+xml"),
}

QUANT_TOPICS = ("quantitative-finance", "algorithmic-trading", "backtesting")


def fixture_json(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def make_handler(
    *, fail: set[str] | None = None, extra_stars: int = 0
) -> Callable[[httpx.Request], httpx.Response]:
    """`fail`: các host (hoặc host+path) trả 500. `extra_stars`: cộng sao vào mọi repo GitHub."""
    fail = fail or set()

    def handler(request: httpx.Request) -> httpx.Response:
        host, path = request.url.host, request.url.path
        query = request.url.params.get("search_query") or request.url.params.get("q") or ""
        if host == "export.arxiv.org" and "q-fin" in query and host not in fail:
            # Giống thực tế: API arXiv chặn (403) nên adapter phải dùng feed chính thức dự phòng.
            return httpx.Response(403)
        if host == "api.github.com" and any(f"topic:{t}" in query for t in QUANT_TOPICS):
            if host in fail:
                return httpx.Response(500)
            data = json.loads((FIXTURES / "github_quant.json").read_bytes())
            for repo in data["items"]:
                repo["stargazers_count"] += extra_stars
            return httpx.Response(200, json=data)
        for key, (filename, content_type) in ROUTES.items():
            key_host, _, key_path = key.partition("/")
            if host != key_host or (key_path and not path.lstrip("/").startswith(key_path)):
                continue
            if host in fail or key in fail:
                return httpx.Response(500)
            body = (FIXTURES / filename).read_bytes()
            if host == "api.github.com" and extra_stars:
                data = json.loads(body)
                for repo in data["items"]:
                    repo["stargazers_count"] += extra_stars
                body = json.dumps(data).encode()
            return httpx.Response(200, content=body, headers={"content-type": content_type})
        if host in fail:
            return httpx.Response(500)
        # Các feed blog còn lại: feed hợp lệ nhưng rỗng.
        if request.url.path.endswith((".xml", "/feed/", "/rss/", "/feed")) or "rss" in path:
            return httpx.Response(200, text=EMPTY_RSS)
        return httpx.Response(404)

    return handler
