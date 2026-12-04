# CLAUDE.md – quy ước cho Claude Code trong repo này

Đặc tả đầy đủ ở [SPEC.md](SPEC.md). Thiết kế ở [docs/](docs/). File này là bản rút gọn để làm việc đúng.

## Dự án là gì

"Học mỗi ngày": site tĩnh tự cập nhật mỗi sáng (tin dev/AI, repo mới, paper, một bài học + quiz + ôn tập SM-2).
Crawler Python chạy trên GitHub Actions, ghi JSON vào `data/`, Astro build, deploy GitHub Pages.
Chủ dự án: AI Engineer ở Hà Nội, đọc trên điện thoại. **Giao diện tiếng Việt; tiêu đề bài gốc giữ tiếng Anh.**
Repo: `pl1201/ai-daily` (**public**, xem ADR-0001).

## Lệnh (`make help` liệt kê đầy đủ)

| Lệnh | Việc |
| --- | --- |
| `make setup` | Cài Python (uv) và Node deps |
| `make crawl` | Chạy crawler thật, ghi `data/<hôm nay>.json` (cần mạng; dùng `GITHUB_TOKEN` và `AGENT_PROVIDER` nếu có) |
| `make sample` | Sinh lại `tests/sample-data/` từ fixture (không mạng) |
| `make dev` | Chạy site local với dữ liệu mẫu, không cần mạng |
| `make build` | Build site + chỉ mục Pagefind (đọc `DATA_DIR`, mặc định `data/`) |
| `make test` | pytest và `node --test` (không mạng). Trình duyệt: `cd site && npx playwright test` |
| `make lint` / `make fmt` | ruff (cả mã Python trong Markdown) + lint bài học |
| `make schema` | Sinh lại `schema/*.json` từ `crawler/models.py` |
| `make lessons-lint` / `verify-sources` / `lessons-run` | cấu trúc bài học / link và paper arXiv / chạy mã trong bài và so kết quả |
| `make papers Q="..."` | tìm paper mới nhất theo chủ đề (kèm abstract) |
| `make agent-eval` / `agent-eval-score` | đánh giá agent trên 20 mục bạn chấm tay |
| `make verify-problems` / `quant-lint` | mô phỏng Monte Carlo của 60 bài xác suất (`ARGS=--write` ghi `_results.json`) / kiểm plan và front-matter |
| `make health` | kiểm sức khỏe: dữ liệu, ngày lỗi liên tiếp, lần chạy theo lịch, secret (cần `gh`) |
| `make approve ARGS="lesson:t/n problem:s alpha:s"` | **chỉ chủ dự án chạy**: đổi `draft` thành `reviewed` cho từng mục được liệt kê |
| `make deepdive-lint` | kiểm gói Đào sâu (`deepdives/`) và chạy lời giải mẫu (ADR-0009) |
| `make alpha-lab` | lint thư viện alpha và so dấu vân tay trên dữ liệu giả (`ARGS=--write` để cập nhật) |
| `make quant-report` / `quant-evening` | số liệu Quant của tuần từ `private/` / xem trước tin Telegram 19:27 |

Môi trường: Windows 11, Python 3.12, uv, Node 24, make, gh.

Bẫy đã gặp trên máy này (đừng "sửa" bằng cách tắt kiểm tra TLS):
- `uv` cần `UV_SYSTEM_CERTS=1` (Makefile đã đặt) vì máy có chứng chỉ gốc riêng; `httpx` dùng `truststore` vì cùng lý do.
- Chạy pytest bằng `uv run python -m pytest`, **không** `uv run pytest` (có thể gọi nhầm pytest ngoài venv).
- pytest dùng `--basetemp=.pytest_tmp` vì `%TEMP%` bị từ chối quyền. Dùng đường dẫn `/` hoặc `pathlib`; không viết script chỉ chạy được trên Linux
nếu không có lý do (CI chạy Linux, máy chủ dự án chạy Windows → cả hai phải chạy được).

## Cấu trúc

`crawler/` (adapters, pipeline, agent, notify) · `schema/` · `data/` · `archive/` · `lessons/<track>/` · `glossary/` ·
`site/` (Astro) · `config/` · `tests/` · `docs/` · `.claude/` · `.github/workflows/`. Sơ đồ trong [docs/architecture.md](docs/architecture.md).

## Quy tắc về nguồn dữ liệu

1. **Kiểm tra trước khi dùng.** Thêm hoặc đổi nguồn/dịch vụ: đọc tài liệu *hiện hành*, ghi endpoint, giới hạn, điều khoản và ngày
   vào [docs/sources.md](docs/sources.md) **trước khi viết code**. Không còn miễn phí hoặc cấm tự động → báo chủ dự án và bỏ.
2. Không scrape HTML. Không tải/chép toàn văn bài có bản quyền. Luôn link về bài gốc. Không lưu PDF arXiv.
3. User-Agent ghi tên dự án; tôn trọng rate limit, `Retry-After` và robots.txt; retry có backoff + jitter.
4. Một nguồn lỗi không làm hỏng cả lần chạy. Chỉ fail khi *tất cả* nguồn lỗi.
5. Test không gọi mạng; dùng fixture trong `tests/fixtures/`.

## Quy tắc về bài học

- Mọi khẳng định có nguồn; `sources` trong front-matter là bắt buộc (≥ 1, ưu tiên tài liệu chính thức).
- Không tự bịa. Không chắc thì ghi "chưa rõ", đừng đoán.
- Template 8 mục ở SPEC mục 9; đọc 8–12 phút; bỏ qua kiến thức quá cơ bản, đi vào ứng dụng và bản chất.
- Ví dụ code phải chạy được trên CPU hoặc GPU ≤ 8 GB VRAM.
- "Tài liệu tham khảo": tài liệu chính thức trước, rồi paper **mới nhất xếp trước**.
- `lesson-writer` luôn để `status: draft`. Chỉ chủ dự án chuyển sang `reviewed`.

## Những việc KHÔNG được làm

- Không khẳng định đã kiểm chứng điều chưa chạy thật (Docker, Kubernetes, Ollama, Telegram, thiết bị di động): ghi rõ là chưa.
- Không đưa số liệu vào bài học mà không chạy mã hoặc đọc nguồn thật (`make lessons-run`, `make verify-sources`).
- Không commit secret (`.env`, token). Thêm biến mới thì cập nhật `.env.example`. Repo là public.
- Không thêm backend, database, đăng nhập, dịch vụ trả phí hoặc thứ gì cần thẻ.
- Không gọi GitHub Models (đã ngừng, xem ADR-0002).
- Không đổi quyết định đã ghi ADR mà không tạo ADR mới và hỏi chủ dự án.
- Không đánh dấu bài `reviewed`; không xóa nhãn "Bản nháp". `make approve` và trang `/duyet` có để **chủ dự án** duyệt; trợ lý không chạy `make approve`.
- Không viết code trước khi tài liệu liên quan của giai đoạn đó được cập nhật.
- Không để workflow commit dữ liệu hỏng schema.

## Mục Quant (xem docs/quant.md, ADR-0006)

- Dữ liệu cá nhân (tiến độ, điểm thi thử, **nhật ký alpha**) chỉ ở localStorage, **không bao giờ** vào repo (repo public); test dùng dữ liệu giả.
- Không kết nối, không tự động hóa, không scrape, **không đọc tài liệu WorldQuant BRAIN**; nội dung BRAIN do chủ dự án nhập tay.
- Mọi bài xác suất có script mô phỏng (hoặc lý do miễn); đề viết mới, không chép sách có bản quyền; luôn `draft`. Kiểm bằng `make verify-problems`; đổi đáp án thì ghi lại `_results.json`.
- Thư viện alpha (`quant/alphas/`, ADR-0007): alpha tự viết từ ý tưởng phổ biến; **không chép công thức từ bài 101 Formulaic Alphas** (WorldQuant giữ bản quyền) hay từ BRAIN; `make alpha-lab` phải xanh (`ARGS=--write` khi đổi biểu thức). Giao diện học thuật ở `site/src/styles/academic.css`.
- Đào sâu (`deepdives/`, ADR-0009): site không gọi API AI; gia sư là prompt sao chép. Paper phải kiểm chứng trước, link mã ghim commit 40 ký tự, lời giải mẫu tự kiểm bằng assert, luôn `draft`.
- Bài học quant (`quant-*`) không vào lịch bài học hằng ngày; không đọc, không kiểm link tới worldquant.com (đã chặn trong `verify_sources`).

## Cách làm việc

- Làm theo giai đoạn (SPEC mục 14). Cuối mỗi giai đoạn: chạy test, cập nhật docs liên quan và `CHANGELOG.md`, commit, rồi tóm tắt:
  đã làm gì, cách tự kiểm tra, rủi ro còn lại.
- Quyết định có nhiều hướng thì hỏi; quyết định đã chốt thì ghi `docs/decisions/ADR-NNNN-*.md`.
- Commit nhỏ, thông điệp tiếng Anh dạng `phase1: add hackernews adapter`.
- Khi đổi code, cập nhật cột "File" trong [docs/flows.md](docs/flows.md).

## Trạng thái hiện tại

Giai đoạn 0-7 đã hiện thực (repo public `pl1201/ai-daily`; giai đoạn 7 = mục Quant). Xem [CHANGELOG.md](CHANGELOG.md).
Việc còn lại của chủ dự án: duyệt 35 bài học nháp (30 AI/Ops + 5 quant) và 60 bài xác suất nháp, điền ngày IQC và checklist tháng trong `quant/plan.yaml`, (tùy chọn) bật Telegram và agent local, chạy `make agent-eval` với model của bạn.
Chưa kiểm chứng: cron 3 sáng liên tiếp, gửi Telegram thật, agent với mô hình thật, cài PWA trên iOS/Android thật. Chi tiết ở [runbook](docs/runbook.md).
