# Học mỗi ngày

Site cá nhân tự cập nhật mỗi sáng: tin dev và AI, repo GitHub mới, paper mới, và một bài học AI/Ops kèm quiz và ôn tập.
Chạy hoàn toàn trên GitHub Actions + GitHub Pages, chi phí 0 đồng.

> **Trạng thái:** Giai đoạn 1 (khung chạy được: Hacker News + GitHub, trang Hôm nay và Trạng thái).
> Chưa có bài học, PWA, Telegram, agent. Lộ trình ở [SPEC.md](SPEC.md) mục 14.

## Chạy thử trong 5 phút

Cần: Python 3.12, [uv](https://docs.astral.sh/uv/), Node 20+, make (Git Bash trên Windows).

```bash
make setup     # cài Python + Node
make test      # 32 test, không cần mạng
make dev       # xem site với dữ liệu mẫu, không cần mạng -> http://localhost:4321/ai-daily/
```

Lấy dữ liệu thật (cần mạng):

```bash
cp .env.example .env            # tùy chọn: điền GITHUB_TOKEN (gh auth token) để Search API nới giới hạn
make crawl                      # ghi data/<hôm nay>.json
make build                      # build site từ data/
```

## Tài liệu

| File | Nội dung |
| --- | --- |
| [SPEC.md](SPEC.md) | Đặc tả dự án |
| [CLAUDE.md](CLAUDE.md) | Quy ước làm việc cho Claude Code |
| [docs/architecture.md](docs/architecture.md) | Kiến trúc và lý do chọn công nghệ |
| [docs/flows.md](docs/flows.md) | 6 luồng, vẽ bằng Mermaid, kèm file code thực hiện từng bước |
| [docs/data-schema.md](docs/data-schema.md) | Các trường dữ liệu |
| [docs/sources.md](docs/sources.md) | Nguồn dữ liệu, giới hạn, điều khoản, ngày kiểm tra |
| [docs/decisions/](docs/decisions/) | Các quyết định kiến trúc (ADR) |
| [CHANGELOG.md](CHANGELOG.md) | Thay đổi theo giai đoạn |

Ảnh chụp màn hình và link site sẽ được thêm sau khi deploy lần đầu.
