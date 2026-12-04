# Học mỗi ngày

Site cá nhân tự cập nhật mỗi sáng: tin dev và AI, repo GitHub mới, paper mới, và một bài học AI/Ops kèm quiz và ôn tập lặp lại.
Chạy hoàn toàn trên GitHub Actions + GitHub Pages, chi phí 0 đồng, không backend, không đăng nhập.

**Site:** https://pl1201.github.io/ai-daily/ · **RSS:** [rss.xml](https://pl1201.github.io/ai-daily/rss.xml)

> **Trạng thái:** Giai đoạn 0-6 xong. 30 bài học (6 lộ trình) và 43 thuật ngữ, **tất cả còn là bản nháp** chờ bạn duyệt.
> Chưa kiểm chứng trên thiết bị thật: cài PWA, Telegram, agent với mô hình thật. Xem [CHANGELOG.md](CHANGELOG.md) và [runbook](docs/runbook.md).

## Có gì

| Phần | Nội dung |
| --- | --- |
| Hôm nay | tin dev/AI, repo mới và "sao tăng nhanh", paper mới, bài học của ngày; phím tắt, lưu, đã đọc |
| Bài học | 30 bài nháp: AI/ML nền tảng, LLM engineering, đánh giá và thống kê, tối ưu inference, MLOps, DevOps/SRE; mỗi bài có nguồn, ví dụ chạy được, quiz 3 câu |
| Ôn tập | thẻ SM-2 từ câu quiz sai và thuật ngữ; streak |
| Tìm kiếm | Pagefind, chạy trong trình duyệt |
| PWA | cài lên màn hình chính, mở offline trang Hôm nay và bài học của ngày |
| Tùy chọn | Telegram buổi sáng, agent biên tập chạy local bằng Ollama |

## Chạy thử trong 5 phút

Cần: Python 3.12, [uv](https://docs.astral.sh/uv/), Node 20+ (dự án dùng 24), make (Git Bash trên Windows).

```bash
make setup     # cài Python + Node
make test      # Python + Node, không cần mạng
make dev       # xem site với dữ liệu mẫu, không cần mạng -> http://localhost:4321/ai-daily/
```

Lấy dữ liệu thật (cần mạng):

```bash
cp .env.example .env     # tùy chọn: điền GITHUB_TOKEN (gh auth token) để Search API nới giới hạn
make crawl               # ghi data/<hôm nay>.json
make build               # build site + chỉ mục tìm kiếm
```

Trên GitHub: workflow `daily` chạy lúc 07:07 giờ Việt Nam mỗi ngày (site ghi "cập nhật mỗi ngày lúc 7h sáng"); chạy tay bằng `gh workflow run daily`. Chi tiết vận hành ở [docs/runbook.md](docs/runbook.md).

## Tài liệu

| File | Nội dung |
| --- | --- |
| [SPEC.md](SPEC.md) | Đặc tả dự án |
| [CLAUDE.md](CLAUDE.md) | Quy ước làm việc cho Claude Code |
| [docs/architecture.md](docs/architecture.md) | Kiến trúc và lý do chọn công nghệ |
| [docs/flows.md](docs/flows.md) | 6 luồng bằng Mermaid, kèm file code từng bước |
| [docs/data-schema.md](docs/data-schema.md) | Các trường dữ liệu |
| [docs/sources.md](docs/sources.md) | Nguồn dữ liệu, giới hạn, điều khoản, ngày kiểm tra |
| [docs/ranking.md](docs/ranking.md) | Công thức xếp hạng và ví dụ tính tay |
| [docs/dao-sau.md](docs/dao-sau.md) | Đào sâu: học một chủ đề AI/ML hoặc Quant tới mức tự cài lại được, gia sư AI bằng prompt sao chép |
| [docs/quant.md](docs/quant.md) | Mục Quant: ôn thi WorldQuant (lộ trình, 60 bài xác suất có mô phỏng, thi thử, nhật ký alpha, thư viện alpha) |
| [docs/agent.md](docs/agent.md) | Agent biên tập: prompt, schema, chốt chặn, đánh giá |
| [docs/lessons-guide.md](docs/lessons-guide.md) | Template bài học, quy trình viết và review |
| [docs/runbook.md](docs/runbook.md) | Workflow đỏ thì làm gì, bật Telegram, đổi token, thêm nguồn |
| [docs/decisions/](docs/decisions/) | Các quyết định kiến trúc (ADR) |
| [docs/learn-from-this-project.md](docs/learn-from-this-project.md) | Mỗi công nghệ trong dự án, link tài liệu gốc, code nên đọc |
| [CHANGELOG.md](CHANGELOG.md) | Thay đổi theo từng giai đoạn |

## Cấu trúc

`crawler/` (Python: adapters, pipeline, agent, notify) · `site/` (Astro) · `lessons/`, `glossary/` (Markdown) · `data/`, `archive/` · `schema/` · `config/` · `tests/`, `site/e2e/` · `docs/` · `.claude/` (subagent và lệnh) · `.github/workflows/`.
