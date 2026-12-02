# Kiến trúc

> Trạng thái: **đã hiện thực** (Giai đoạn 0-6). Chi tiết từng luồng và file ở [flows.md](flows.md).

## Mục lục

1. [Bức tranh tổng thể](#1-bức-tranh-tổng-thể)
2. [Thành phần và vai trò](#2-thành-phần-và-vai-trò)
3. [Vì sao chọn công nghệ này](#3-vì-sao-chọn-công-nghệ-này)
4. [Ràng buộc quyết định thiết kế](#4-ràng-buộc-quyết-định-thiết-kế)
5. [Mô hình tin cậy và lỗi](#5-mô-hình-tin-cậy-và-lỗi)
6. [Điều chỉnh so với SPEC](#6-điều-chỉnh-so-với-spec)

## 1. Bức tranh tổng thể

Không có server. Toàn bộ hệ thống là một **pipeline chạy theo lịch** ghi ra file JSON trong repo, và một
**site tĩnh** đọc các file đó lúc build. Trạng thái cá nhân của người đọc nằm trong trình duyệt.

```mermaid
flowchart TB
  subgraph GH[GitHub - miễn phí, repo public]
    direction TB
    CRON[Actions cron\n00:07 UTC = 07:07 VN] --> CRAWLER
    subgraph CRAWLER[crawler/ Python 3.12]
      AD[adapters/] --> PIPE[pipeline/\nnormalize - dedupe - rank]
      PIPE --> AG[agent/ tùy chọn]
    end
    CRAWLER --> DATA[(data/*.json\ncommit vào repo)]
    LESSONS[(lessons/ glossary/\nmarkdown)] --> SITE
    DATA --> SITE[site/ Astro build\n+ Pagefind]
    SITE --> PAGES[GitHub Pages]
  end
  EXT[(Nguồn ngoài:\nHN, GitHub, arXiv, HF,\nRSS, dev.to, Lobsters)] --> AD
  LESSONS -. tag liên kết .-> PIPE
  PAGES --> PWA[Trình duyệt / PWA\nlocalStorage: đã đọc, lưu,\nSM-2, streak]
  CRAWLER -. tùy chọn .-> TG[Telegram Bot]
  TG --> PHONE[Điện thoại]
  PAGES --> PHONE
```

## 2. Thành phần và vai trò

| Thành phần | Thư mục | Vai trò | Không làm |
| --- | --- | --- | --- |
| Adapters | `crawler/adapters/` | Mỗi nguồn một file, cùng interface `fetch() -> list[RawItem]`; tự xử lý retry, rate limit | Không biết gì về xếp hạng hoặc giao diện |
| Pipeline | `crawler/pipeline/` | Chuẩn hóa về `Item`, khử trùng lặp, xếp hạng, gắn liên kết bài học/thuật ngữ | Không gọi mạng |
| Agent biên tập | `crawler/agent/` | Viết "Sáng nay có gì" và "Vì sao đáng đọc"; mặc định TẮT | Không bịa dữ kiện; lỗi thì bỏ qua |
| Thông báo | `crawler/notify/` | Gửi Telegram | Không là điều kiện để lần chạy thành công |
| Storage | `data/`, `archive/` | `data/YYYY-MM-DD.json`, `data/index.json`; gộp dữ liệu > 90 ngày | Không có DB |
| Schema | `schema/` | JSON Schema cho file ngày, index, output agent | |
| Nội dung học | `lessons/`, `glossary/` | Markdown + front-matter; nguồn bắt buộc | Không xuất bản bài chưa có `sources` |
| Site | `site/` | Astro tĩnh: Hôm nay, bài học, ôn tập, đã lưu, lưu trữ, `/status`, tìm kiếm | Không gọi API lúc chạy, trừ localStorage |
| Cấu hình | `config/` | `sources.yaml` (bật/tắt, giới hạn), `interests.yaml` (từ khóa, trọng số) | Không chứa secret |
| Tự động hóa | `.github/workflows/` | `daily.yml`, `ci.yml`, `link-check.yml` | |
| Công cụ phát triển | `.claude/` | Subagent và slash command | Không chạy trong sản phẩm |

**Ranh giới quan trọng nhất:** crawler chỉ giao tiếp với site qua *file JSON đã qua kiểm tra schema*. Nhờ đó
site test được bằng dữ liệu mẫu, không cần mạng (`make dev`).

## 3. Vì sao chọn công nghệ này

| Lựa chọn | Lý do | Đánh đổi |
| --- | --- | --- |
| **Python 3.12 + uv** | Hệ sinh thái crawl/RSS/pydantic tốt; bạn quen Python; uv cài nhanh và khóa phiên bản | Hai ngôn ngữ trong repo (Python + TS) |
| **httpx** | Client hiện đại, timeout/retry rõ ràng, dễ mock trong test | |
| **feedparser** | Xử lý RSS/Atom lộn xộn ngoài thực tế | |
| **pydantic v2** | Mô hình dữ liệu có kiểm tra; sinh JSON Schema để site và test dùng chung | |
| **Astro (static)** | Gửi gần như 0 JS mặc định → nhanh trên điện thoại (Lighthouse ≥ 90); đọc JSON và markdown lúc build; Content Collections | Cần Node trong CI |
| **Pagefind** | Tìm kiếm phía client không cần server, index sinh lúc build | Index tăng theo số trang; ổn với quy mô cá nhân |
| **GitHub Actions + Pages** | Miễn phí cho repo public, không cần thẻ | Cron có thể trễ/bị bỏ; repo phải public ([ADR-0001](decisions/ADR-0001-stack-and-hosting.md)) |
| **JSON trong git** thay vì DB | Lịch sử miễn phí, diff đọc được, giữ repo "có hoạt động" | Repo lớn dần → gộp vào `archive/` sau 90 ngày |
| **localStorage** cho trạng thái cá nhân | Không đăng nhập, không backend | Không đồng bộ giữa thiết bị → có export/import JSON |
| **SM-2** | Thuật toán lặp lại ngắt quãng đơn giản, đủ dùng, dễ test | Không tối ưu bằng FSRS; có thể nâng cấp sau |

## 4. Ràng buộc quyết định thiết kế

1. **Chi phí 0, không thẻ.** Loại GitHub Models (đã ngừng), mọi API trả phí. Xem [sources.md](sources.md).
2. **Repo public.** Pages và Actions miễn phí chỉ như mong muốn với repo public. Hệ quả: **không bao giờ để dữ liệu riêng
   tư vào repo**; trạng thái cá nhân ở lại trong trình duyệt.
3. **Không scrape, không chép toàn văn.** Chỉ metadata + mô tả ngắn + link gốc.
4. **Một nguồn chết không làm chết cả lần chạy.** Chỉ khi *tất cả* nguồn chết thì fail.
5. **Site build từ file, không từ mạng.** Build lỗi → giữ bản deploy cũ.
6. **Cron GitHub không đáng tin tuyệt đối** → có `workflow_dispatch` và trang `/status` cho biết lần chạy gần nhất.
7. **Đọc trên điện thoại, 15–20 phút** → ít JS, chữ lớn, offline cho trang Hôm nay và bài học của ngày.

## 5. Mô hình tin cậy và lỗi

Chi tiết ở [flows.md](flows.md) mục 4.5. Tóm tắt:

| Sự cố | Phản ứng | Người dùng thấy |
| --- | --- | --- |
| 1 nguồn lỗi | Retry có backoff, rồi bỏ qua, ghi log | `/status` đánh dấu nguồn lỗi; mục đó ít item hơn |
| Agent lỗi hoặc output sai schema | Dùng tóm tắt mặc định | Không có dòng "Vì sao đáng đọc" |
| Tất cả nguồn lỗi | Workflow fail → GitHub gửi email | Trang vẫn là bản hôm qua |
| Build/deploy lỗi | Giữ bản deploy cũ | Trang vẫn là bản hôm qua |
| Cron không chạy | Không có tự cảnh báo → xem `/status` | "Cập nhật lần cuối" cũ |
| Telegram lỗi | Ghi log, không fail workflow | Không có tin nhắn sáng |

## 6. Điều chỉnh so với SPEC

| SPEC nói | Thực tế đã kiểm tra | Quyết định |
| --- | --- | --- |
| Agent dùng GitHub Models trong Actions | Dịch vụ đã ngừng 2026-07-30 | Agent chỉ chạy **local bằng Ollama**; interface cho phép thêm provider miễn phí khác sau ([ADR-0002](decisions/ADR-0002-agent-provider.md)) |
| RSS từ Anthropic, Meta AI | Không có RSS chính thức (404) | Bỏ theo đúng luật "không có RSS thì bỏ"; thêm Meta Engineering, NVIDIA, AWS, Mistral, Google ([ADR-0003](decisions/ADR-0003-source-selection.md)) |
| Cron 07:00 VN (00:00 UTC) | Đầu giờ là lúc tải cao, dễ trễ/bỏ | Đặt `7 0 * * *` (07:07 VN) |
| HN: "API chính thức hoặc Algolia" | Firebase cần 500 request item để xếp theo điểm | Dùng Algolia (1 request, lọc theo điểm + thời gian); Firebase là dự phòng |
