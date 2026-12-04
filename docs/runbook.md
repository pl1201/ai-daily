# Runbook: vận hành hằng ngày

> Mọi lệnh `gh` cần đã đăng nhập (`gh auth status`). Repo: `pl1201/ai-daily`.

## Mục lục

0. [Kiểm chứng lần đầu](#0-kiểm-chứng-lần-đầu-việc-chỉ-bạn-làm-được)
1. [Kiểm tra nhanh mỗi sáng](#1-kiểm-tra-nhanh-mỗi-sáng)
2. [Workflow `daily` bị đỏ](#2-workflow-daily-bị-đỏ)
3. [Trang không có dữ liệu mới](#3-trang-không-có-dữ-liệu-mới)
4. [Chạy lại một lần](#4-chạy-lại-một-lần)
   - [Bảo đảm cập nhật 7h sáng](#4b-bảo-đảm-cập-nhật-7h-sáng)
5. [Cron bị GitHub tự tắt](#5-cron-bị-github-tự-tắt)
6. [Bật Telegram, đổi token](#6-bật-telegram-đổi-token)
7. [Thêm, tắt, sửa nguồn](#7-thêm-tắt-sửa-nguồn)
8. [Dữ liệu hỏng hoặc sai](#8-dữ-liệu-hỏng-hoặc-sai)
9. [Đổi tên tài khoản hoặc repo](#9-đổi-tên-tài-khoản-hoặc-repo)
10. [Duyệt bài học nháp](#10-duyệt-bài-học-nháp)
11. [Sự cố môi trường local (Windows)](#11-sự-cố-môi-trường-local-windows)
12. [Bảng tra cứu nhanh](#12-bảng-tra-cứu-nhanh)

## 0. Kiểm chứng lần đầu (việc chỉ bạn làm được)

Nhiều thứ đã chạy trong test nhưng **chưa ai thấy chạy thật**. Làm lần lượt rồi ghi ngày vào bảng cuối mục.

1. **Kiểm tra tổng quan:** `make health` (cần `gh` đã đăng nhập). Nó báo tuổi dữ liệu, nguồn lỗi liên tiếp, đã có lần chạy theo lịch chưa và secret Telegram. `make health ARGS=--strict` thoát mã 1 nếu có mục ✗.
2. **Cron 07:07:** sau 07:30 sáng mai chạy `gh run list --workflow daily --event schedule --limit 3`. Phải thấy một lần `schedule` thành công. GitHub có thể trễ vài phút, hiếm khi bỏ lượt. Lặp lại 3 sáng liên tiếp. Cron tắt sau 60 ngày repo không hoạt động: xem mục 5.
3. **Telegram:** làm theo mục 6, rồi `gh workflow run quant-evening` và `gh workflow run daily`. Phải có 2 tin trên điện thoại. Tin sáng nếu có nguồn lỗi 3 ngày liên tiếp sẽ có dòng ⚠️.
4. **Cài trên điện thoại (PWA):** mở https://pl1201.github.io/ai-daily/ → "Thêm vào màn hình chính". Bật chế độ máy bay rồi mở lại: trang Hôm nay, bài học của ngày và bài xác suất của ngày phải đọc được. Làm một bài xác suất offline, bật mạng lại, kiểm tiến độ còn.
5. **Đồng bộ:** Cài đặt → "Đồng bộ giữa các thiết bị". Máy đầu: nhập token và cụm mật khẩu, bấm "Đồng bộ ngay", ghi lại Gist ID. Điện thoại: dán ID, cùng cụm mật khẩu. Kiểm nhật ký và thẻ ôn xuất hiện ở cả hai. (Mới chỉ kiểm bằng GitHub giả.)

| Việc | Ngày bạn kiểm chứng | Kết quả |
| --- | --- | --- |
| Cron theo lịch 3 sáng liên tiếp | | |
| Tin Telegram sáng | | |
| Tin Telegram tối | | |
| PWA trên iPhone/Android, offline | | |
| Đồng bộ Gist giữa hai thiết bị | | |

## 1. Kiểm tra nhanh mỗi sáng

- Mở site → **Trạng thái** (`/status`): ngày dữ liệu, nguồn nào `Lỗi` và số ngày lỗi liên tiếp, cảnh báo nếu dữ liệu cũ hơn 36 giờ. Trang **Hôm nay** tự hiện thanh cảnh báo khi dữ liệu cũ hơn 30 giờ.
- Hoặc chạy `make health`.
- Hoặc: `gh run list --workflow daily --limit 3`.
- Email của GitHub báo khi workflow thất bại (cài đặt thông báo Actions của tài khoản).

## 2. Workflow `daily` bị đỏ

`gh run view <id> --log-failed` rồi tra bảng:

| Job/bước đỏ | Nguyên nhân thường gặp | Cách xử lý |
| --- | --- | --- |
| `crawl` → Crawl, thoát mã **1** | **Tất cả** nguồn lỗi (mạng GitHub Actions hoặc nguồn đồng loạt hỏng) | Chạy lại sau ít phút; nếu lặp lại, đọc log từng nguồn |
| `crawl` → Crawl, thoát mã **2** | Dữ liệu sai schema (adapter trả dữ liệu lạ) | Không có file nào được ghi. Xem thông điệp `SchemaError`; sửa adapter và test, thêm fixture |
| `crawl` → Commit dữ liệu | Đẩy bị từ chối (nhánh mặc định có quy tắc bảo vệ) | Cho phép `github-actions[bot]` đẩy `data/` hoặc đổi quy tắc |
| `build` | Lỗi Astro/Pagefind (nội dung bài học hỏng, schema thay đổi) | Đọc log; chạy `make lint test` local; **trang cũ vẫn phục vụ** vì `deploy` không chạy |
| `deploy` | Pages chưa bật hoặc quyền | Settings → Pages → Source: *GitHub Actions* |
| `notify` | Token/chat sai | Không làm workflow đỏ (xem [mục 6](#6-bật-telegram-đổi-token)) |

Luật vàng: một nguồn lỗi **không** làm đỏ workflow; chỉ khi tất cả nguồn lỗi. Nguồn lỗi nhìn ở `/status`.

## 3. Trang không có dữ liệu mới

1. `/status` cho biết "tạo lúc" của lần chạy cuối. Nếu cũ: workflow có chạy không? (`gh run list --workflow daily`).
2. Không có lần chạy mới nào → khả năng cao cron bị tắt ([mục 5](#5-cron-bị-github-tự-tắt)), hoặc bị trễ/bỏ do tải cao của GitHub (đã tránh đầu giờ bằng phút `07`).
3. Có lần chạy nhưng dữ liệu cũ → xem job `crawl` có commit không (`git log -- data`).

## 4. Chạy lại một lần

```bash
gh workflow run daily          # chạy lại lần của HÔM NAY (ghi đè file ngày)
gh run watch                   # xem tiến trình
```

Không backfill được ngày cũ: các nguồn chỉ trả "24 giờ qua / 7 ngày qua" tính từ lúc gọi. Chạy lại không xóa phần agent đã có trong ngày ([agent.md](agent.md)).

## 4b. Bảo đảm cập nhật 7h sáng

Tài liệu GitHub (đọc 2026-12-03): lịch `schedule` "can be delayed during periods of high loads", và "some queued jobs may be dropped"; không có cam kết giờ chính xác. Thực tế: 3 mốc lịch đầu tiên (2-3/12/2026) không chạy dù cấu hình đúng; sau đó lịch bắt đầu chạy nhưng trễ: `quant-evening` 19:27 chạy lúc 22:11 ngày 3/12 (trễ ~2 giờ 45), `daily` 07:07 chạy lúc 07:47 ngày 4/12 (trễ 40 phút). Vì vậy:

1. **Ba lượt thử mỗi sáng:** `daily` có lịch 07:07, 07:37 và 09:17 giờ VN. Job `gate` (`crawler/should_run.py`) bỏ qua lượt theo lịch nếu đã có `data/<hôm nay>.json`, nên chỉ một lượt thật sự crawl và gửi Telegram. Chạy tay (`gh workflow run daily`) luôn chạy.
2. **Dự phòng ngoài GitHub (tùy chọn, cần máy bạn bật):** `scripts/kick-daily.ps1` hỏi GitHub đã có dữ liệu hôm nay chưa; chưa có thì gọi `gh workflow run daily`. Đăng ký chạy 07:45 mỗi ngày bằng Task Scheduler:
   ```powershell
   schtasks /Create /SC DAILY /ST 07:45 /TN "ai-daily-kick" /TR "powershell -NoProfile -ExecutionPolicy Bypass -File d:\ai_daily\scripts\kick-daily.ps1"
   ```
   Gỡ: `schtasks /Delete /TN "ai-daily-kick" /F`. Không lưu token nào mới: script dùng `gh` đã đăng nhập trên máy bạn.
3. **Theo dõi:** trang Hôm nay ghi rõ "bản tin sáng nay chưa có" khi đã qua 07:37 mà chưa có dữ liệu ngày; `make health` cho biết lượt theo lịch nào đã chạy.

## 5. Cron bị GitHub tự tắt

Repo public bị tắt cron nếu **60 ngày không có hoạt động** ([sources.md](sources.md) mục 2). Commit dữ liệu hằng ngày là hoạt động, nhưng chưa xác nhận commit của bot có được tính.

- Dấu hiệu: tab Actions có biểu ngữ "scheduled workflows are disabled".
- Bật lại: `gh workflow enable daily` (hoặc nút *Enable workflow* trên tab Actions).
- Phòng ngừa: thỉnh thoảng tự đẩy một commit bất kỳ; xem `/status` định kỳ. Nếu cron vẫn bị tắt dù có commit của bot, thêm workflow giữ hoạt động và ghi ADR.

## 6. Bật Telegram, đổi token

1. Trong Telegram, nhắn [@BotFather](https://t.me/BotFather) → `/newbot` → lấy **token**.
2. Nhắn một tin bất kỳ cho bot vừa tạo (mở cuộc trò chuyện với nó).
3. Lấy `chat_id`: mở `https://api.telegram.org/bot<TOKEN>/getUpdates` trong trình duyệt và đọc `message.chat.id`.
4. Lưu secret (không dán vào chat hay commit):
   ```bash
   gh secret set TELEGRAM_BOT_TOKEN      # dán token khi được hỏi
   gh secret set TELEGRAM_CHAT_ID
   ```
5. Thử ngay: `gh workflow run daily`; tin đến sau khi deploy xong.

Tin Quant buổi tối dùng **cùng hai secret** nhưng là workflow riêng `quant-evening` (cron `27 12 * * *` UTC = 19:27 giờ VN, thường trễ vài phút). Thử ngay: `gh workflow run quant-evening`; xem trước nội dung không cần token: `make quant-evening`. Tin chỉ có việc tối nay (từ `quant/plan.yaml`) và bài xác suất của ngày; không có tiến độ cá nhân vì Actions không thấy trình duyệt của bạn. **Chưa kiểm chứng việc gửi thật.**

Đổi token: lặp lại `gh secret set TELEGRAM_BOT_TOKEN` (và thu hồi token cũ ở BotFather). Tắt: `gh secret delete TELEGRAM_BOT_TOKEN`; job `notify` tự bỏ qua khi thiếu secret. Token không bao giờ được ghi log (có test).

### Việc thường làm cho mục Quant

- **Điền ngày IQC 2027** khi có lịch: sửa mốc `date: null` thành `YYYY-MM-DD` trong [`quant/plan.yaml`](../quant/plan.yaml), `make quant-lint`, commit.
- **Điền checklist tháng:** mục `months → checklist` trong `quant/plan.yaml` (công khai, đừng ghi gì riêng tư). Tick nằm trong trình duyệt.
- **Sao lưu:** vào `/quant` bấm "Xuất JSON" mỗi Chủ nhật; trình duyệt (nhất là Safari trên iPhone) có thể xóa dữ liệu web. Muốn báo cáo tuần có số liệu cá nhân, đặt file xuất vào `private/` (đã gitignore, **không commit**) rồi chạy `make quant-report` hoặc `/weekly-report`.
- **Thêm bài xác suất:** `/add-problem <chủ đề> <độ khó>`; kiểm: `make verify-problems`. CI đỏ ở bước "Mô phỏng Monte Carlo" nghĩa là một đáp án lệch quá 4 sai số chuẩn hoặc `_results.json` cũ: chạy `make verify-problems ARGS=--write` sau khi chắc đáp án đúng.
- **Duyệt bài xác suất/bài học quant:** như mục 10; chỉ bạn đổi `draft` thành `reviewed` (kèm `last_verified`).

## 7. Thêm, tắt, sửa nguồn

- **Tắt** một nguồn: `enabled: false` trong [`config/sources.yaml`](../config/sources.yaml) (với RSS: xóa dòng feed).
- **Thêm**: dùng lệnh `/add-source <tên>` trong Claude Code (kiểm tra điều khoản → fixture → test → đăng ký) hoặc làm tay theo [flows.md](flows.md) mục 4.6. Luôn cập nhật [sources.md](sources.md) trước.
- **Nguồn đổi định dạng**: `/status` hiện `Lỗi` kèm thông điệp; bổ sung fixture mới và sửa adapter.
- **GitHub Search bị giới hạn**: có `GITHUB_TOKEN` thì 30 request/phút, không có thì 10; adapter chỉ dùng ~6 request.

## 8. Dữ liệu hỏng hoặc sai

- Xóa file ngày hỏng (`data/YYYY-MM-DD.json`) và dòng tương ứng trong `days` của `data/index.json` (đặt `latest` về ngày hợp lệ gần nhất), commit, rồi `gh workflow run daily` để có ngày mới. Index chỉ được cập nhật cho ngày vừa ghi, không tự dựng lại từ đầu.
- File hỏng không chặn pipeline: `load_previous` bỏ qua file đọc không được và thử file cũ hơn.
- Item sai (nguồn trả dữ liệu rác): xem tại [`docs/ranking.md`](ranking.md); chỉnh bộ lọc hoặc từ khóa rồi chạy lại.
- Dữ liệu cũ hơn 90 ngày nằm ở `archive/YYYY-MM.json`; muốn xem lại cấu trúc: [data-schema.md](data-schema.md).

## 9. Đổi tên tài khoản hoặc repo

Cập nhật: `site/astro.config.mjs` (`site`, `base`), `config/sources.yaml` (`user_agent`, `site_url`), `docs/` và README (link), `.claude/` nếu có đường dẫn. Đổi tên repo thì URL Pages đổi theo: chạy `gh workflow run daily` để deploy lại với `base` mới. Playwright đọc `base` qua `playwright.config.ts` (`/ai-daily/`): sửa `baseURL` và test `manifest.start_url`.

## 10. Duyệt bài học nháp

1. Chạy `make lessons-lint verify-sources lessons-run` (cấu trúc, link/paper, mã chạy ra đúng kết quả đã ghi).
2. Dùng `/review-lessons` để subagent `lesson-reviewer` đối chiếu từng khẳng định với nguồn.
3. Đọc bài; nếu đạt, đổi `status: reviewed` và đặt `last_verified: <hôm nay>` (lint bắt buộc có ngày). Nhãn "Bản nháp" tự biến mất.
4. Quy trình đầy đủ: [lessons-guide.md](lessons-guide.md).

## 11. Sự cố môi trường local (Windows)

| Triệu chứng | Nguyên nhân | Cách xử lý |
| --- | --- | --- |
| Playwright: `page.goto` lượt đầu treo tới hết 45 giây, chạy lẻ từng test thì qua | `baseURL` dùng `localhost` mà server preview chỉ nghe `127.0.0.1`; Windows thử IPv6 `::1` trước | Đã sửa: `baseURL` là `http://127.0.0.1:4321`. Thêm nữa, nhiều worker cùng lúc làm server preview nghẽn (lỗi ngẫu nhiên ở test khác nhau mỗi lần): local cố định 2 worker (`workers` trong `site/playwright.config.ts`). Nếu vẫn treo: `npx astro preview stop` rồi chạy lại |
| `uv`: `invalid peer certificate: UnknownIssuer` | máy có chứng chỉ gốc riêng (proxy/phần mềm bảo mật) | `UV_SYSTEM_CERTS=1` (Makefile đã đặt); **đừng** tắt kiểm tra TLS |
| `httpx`: `CERTIFICATE_VERIFY_FAILED` | `httpx` mặc định dùng bộ chứng chỉ riêng | dự án đã dùng `truststore`; nếu vẫn lỗi, kiểm tra chứng chỉ hệ thống |
| `uv run pytest` báo thiếu module | gọi nhầm pytest ngoài venv | dùng `uv run python -m pytest` (Makefile đã vậy) |
| `PermissionError` ở `%TEMP%\pytest-of-…` | quyền thư mục tạm | cấu hình đã đặt `--basetemp=.pytest_tmp` |
| In tiếng Việt ra console lỗi `UnicodeEncodeError` | console cp1252 | CLI đã ép UTF-8; với script riêng thêm `PYTHONUTF8=1` |
| `astro preview` từ chối chạy | còn một preview khác đang chạy | `npx astro preview stop` |
| Docker daemon không chạy | Docker Desktop chưa mở | không cần cho dự án này; chỉ ảnh hưởng thử Dockerfile trong bài học |

## 12. Bảng tra cứu nhanh

| Việc | Lệnh |
| --- | --- |
| Cài đặt | `make setup` |
| Xem site với dữ liệu mẫu | `make dev` |
| Lấy dữ liệu thật | `make crawl` |
| Test (Python + Node) | `make test` |
| Smoke test trình duyệt | `cd site && npx playwright test` |
| Lint (ruff + bài học) | `make lint` |
| Kiểm chứng nguồn bài học | `make verify-sources` |
| Chạy mã trong bài học | `make lessons-run` |
| Đánh giá agent | `make agent-eval` / `make agent-eval-score` |
| Gộp dữ liệu > 90 ngày | `uv run python -m crawler.archive` (workflow tự chạy) |
| Chạy workflow ngay | `gh workflow run daily` |
