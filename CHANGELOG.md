# Changelog

## [Chưa phát hành]

### Đường ống tri thức, bước 1 (2026-12-06, ADR-0010)

- Lưu **abstract đầy đủ** của paper (arXiv, HF Daily Papers, arXiv quant) vào `abstracts/YYYY-MM.jsonl`, không trùng id; file ngày vẫn chỉ giữ tóm tắt ≤ 300 ký tự. Đây là dữ liệu cho trích xuất đồ thị tri thức và đánh giá xếp hạng ở các bước sau.
- Trang `/status` có mục **Số liệu vận hành**: số ngày có bản tin trên khoảng, ngày thiếu, chuỗi ngày, lượt theo lịch/chạy tay, độ trễ trung vị và lớn nhất so với 07:07, tỉ lệ thành công từng nguồn.
- Chưa làm (chờ dữ liệu hoặc cài đặt): agent Ollama và bộ đánh giá ~100 mục, khử trùng ngữ nghĩa, đồ thị tri thức, đánh giá xếp hạng.

### Giai đoạn 7 – Mục Quant (2026-12-02)

- **Q0:** `QUANT.md`, `docs/quant.md`, hai luồng 4.7 và 4.8 trong `docs/flows.md`, ADR-0006.
- **Q1:** `quant/plan.yaml` + `crawler/quant.py` + `site/src/lib/quant-plan.ts` đối chiếu bằng golden; trang `/quant`; thanh điều hướng có Quant ("Đã lưu" xuống chân trang); phím `q`.
- **Q2-Q3:** khung bài xác suất (`quant_problems.py`), KaTeX, bộ mô phỏng Monte Carlo (`quant_sim.py`, `make verify-problems`, `_results.json`, seed cố định, ngưỡng 4 sai số chuẩn và kiểm độ chính xác), SM-2 quant tách biệt; **60 bài xác suất** (8 chủ đề) đều qua mô phỏng, đều `draft`.
- **Q4-Q5:** thi thử (lấy mẫu có trọng số, chấm đáp án nhập, biểu đồ tuần); nhật ký alpha (quy tắc 3 biến thể, thống kê, luyện trình bày, export JSON/CSV, import). Dữ liệu chỉ ở localStorage `ai-daily:quant:v1`, `private/` đã gitignore.
- **Q6:** 5 bài học quant (xác suất, thống kê, tài chính, BRAIN là khung trống, phỏng vấn), đều `draft`, ví dụ mã đã chạy; track `quant-*` không vào lịch bài học hằng ngày.
- **Q7:** tin quant: `arxiv_quant` (feed dự phòng vì API 403), `github_quant`, 3 blog RSS; `sections.quant` tùy chọn; giới hạn 5 mục mỗi nguồn; ghi nguồn đã kiểm và nguồn bị bỏ vào `docs/sources.md`. Kiểm link bỏ qua WorldQuant.
- **Q8:** subagent `quant-problem-writer`, `lesson-reviewer` biết kiểm bài xác suất, lệnh `/add-problem`, workflow `quant-evening` (Telegram 19:27), `make quant-report` cho `/weekly-report`, bước mô phỏng trong CI, PWA lưu bài của ngày, test Playwright (làm bài, thi thử, nhật ký, export/import).
- **Đã chạy thật trên GitHub (2026-12-02):** CI xanh, `daily` với nguồn tin quant (15 tin từ 5 nguồn), `quant-evening` (bỏ qua gửi vì thiếu secret).
- **Chưa kiểm chứng:** gửi Telegram thật, cron `quant-evening` nhiều ngày liên tiếp, thiết bị thật. Bài xác suất và bài học chờ chủ dự án duyệt.

### Đào sâu: học AI bằng AI (2026-12-04)

- Mục mới `/dao-sau` (ADR-0009, thiết kế ở `docs/dao-sau.md`): mỗi gói 2-3 tuần, 5 chặng (bản đồ, hỏi gia sư, đọc mã, tự cài lại, viết và chia sẻ). Gia sư là **prompt sao chép** sang chatbot bạn dùng; prompt bắt chỉ ra chỗ trong paper và nói "không chắc" khi không chắc. Site không gọi API AI nào.
- Nhật ký đào sâu có mục "gia sư AI sai ở đâu"; bài phân tích viết ngay trên trang, tự chấm 6 tiêu chí, xuất .md. Dữ liệu ở localStorage `ai-daily:deep:v1`, đi kèm đồng bộ Gist mã hóa.
- Hai gói nháp: **Linear attention và delta rule** (paper DeltaNet arXiv:2406.06484, Transformers are RNNs, Gated DeltaNet; mã `fla-org/flash-linear-attention` ghim commit 39f2d40) và **IR sau chi phí giao dịch** (arXiv:2105.10306). Lời giải mẫu tự kiểm bằng assert; phần 3 của gói AI tự kiểm được dạng song song theo khối của delta rule (sai khác 1e-15).
- Mọi thẻ paper (AI và arXiv q-fin) có nút "Đào sâu"; buổi học tối có bước tùy chọn "Đào sâu 45 phút" khi đang học một gói. `make deepdive-lint` và bước CI.
- Nguồn kiểm chứng 2026-12-04: ba trang arXiv (tiêu đề, tác giả, ngày v1), repo fla-org (giấy phép MIT, đường dẫn file tồn tại ở commit được ghim).

### Bảo đảm cập nhật 7h sáng (2026-12-03)

- Phát hiện: 3 mốc lịch đầu tiên (06:07 và 19:27 ngày 2/12, 07:07 ngày 3/12) đều không chạy dù cấu hình đúng; sau đó lịch chạy nhưng trễ (19:27 → 22:11 ngày 3/12; 07:07 → 07:47 ngày 4/12). Tài liệu GitHub nói lịch có thể trễ hoặc bị bỏ khi tải cao.
- `daily` có 3 lượt mỗi sáng (07:07, 07:37, 09:17 giờ VN) và job `gate` bỏ qua lượt theo lịch khi đã có dữ liệu hôm nay (không crawl hai lần, không gửi Telegram hai lần).
- Trang Hôm nay và /status: "Lần kế tiếp" tính theo các lượt còn lại trong sáng; quá 07:37 mà chưa có bản tin hôm nay thì ghi rõ. Sửa lỗi cũ: trước đây trang ghi "lần kế tiếp: ngày mai" dù sáng nay chưa cập nhật.
- `scripts/kick-daily.ps1`: dự phòng tùy chọn bằng Task Scheduler trên máy bạn (runbook mục 4b).

### Đồng bộ, buổi học dẫn đường, duyệt nội dung, sức khỏe (2026-12-02)

- **Đồng bộ Gist mã hóa** (Cài đặt): gộp theo hợp tiến độ AI/Ops và Quant giữa các thiết bị; mã hóa PBKDF2 → AES-GCM trong trình duyệt vì Gist "bí mật" không riêng tư; token mặc định chỉ ở sessionStorage. Kiểm bằng GitHub giả (hai thiết bị, sai mật khẩu, lỗi 401/403/404). Chưa kiểm với GitHub thật. ADR-0008.
- **`/quant/session`:** buổi học tối dẫn đường theo tuần mẫu, bước tự nhận biết xong, tổng kết cuối buổi.
- **`/duyet` + `make approve`:** danh sách tiêu chí duyệt 107 bản nháp và lệnh duyệt do chủ dự án tự chạy (có `--dry-run`, lint lại, hoàn tác khi lỗi). Không nội dung nào bị đổi sang `reviewed`.
- **Sức khỏe:** thanh cảnh báo dữ liệu cũ hơn 30 giờ, cột "Lỗi liên tiếp" ở /status, cảnh báo trong tin Telegram từ 3 ngày, `make health`. Phát hiện: `gh run list --event schedule` rỗng, tức cron chưa từng chạy theo lịch; chưa có secret Telegram.
- Sửa: `last_verified` của alpha phải là ngày (YAML đọc `2026-12-02` thành ngày; test duyệt phát hiện).
- Sửa test trình duyệt chập chờn trên Windows: `baseURL` của Playwright đổi từ `localhost` sang `127.0.0.1` (server chỉ nghe IPv4, `localhost` thử IPv6 trước) và cố định 2 worker khi chạy local (nhiều worker làm server preview nghẽn). Kết quả: 147 test qua trong 46 giây.
- Runbook mục 0: các bước kiểm chứng lần đầu mà chỉ chủ dự án làm được (cron, Telegram, PWA trên điện thoại, đồng bộ).

### Lịch cập nhật 7h sáng (2026-12-02)

- Cron của `daily` đổi từ `7 23 * * *` (06:07 giờ VN) sang `7 0 * * *` (07:07 giờ VN). Trang Hôm nay và /status ghi "Tin được tự động cập nhật thêm mỗi ngày lúc 7h sáng (giờ Việt Nam, có thể trễ vài phút)" kèm "Lần kế tiếp". `update-schedule.ts` có test khớp với dòng cron trong workflow. Chưa kiểm chứng: lần chạy theo cron 07:07 đầu tiên (ngày mai).

### Thư viện alpha và giao diện học thuật (2026-12-02)

- **Thư viện alpha** (`/quant/alpha`, 12 alpha, 6 họ): ý tưởng kinh tế, giải nghĩa biểu thức, biểu thức chạy được bằng bộ đánh giá an toàn (duyệt AST) trên dữ liệu giả, dấu vân tay (turnover, Sharpe trên bảng ngẫu nhiên và bảng có hiệu ứng đảo chiều, ma trận tương quan) được CI chạy lại; ô **Ghi chú BRAIN** riêng tư (localStorage, `alpha_notes`); nút điền sẵn nhật ký. ADR-0007.
- **Không chép 101 Formulaic Alphas:** đọc bài thấy WorldQuant giữ bản quyền công thức (Phụ lục B) nên chỉ dẫn link; alpha do dự án tự viết. Có test chặn trùng các công thức đã đọc.
- **Giao diện học thuật toàn site:** chữ có chân tự host, nền giấy, đầu trang kiểu tạp chí, đường kẻ thay thẻ nổi, bảng booktabs, khối Tóm tắt, tiêu đề đánh số, biểu thức đánh số, Tài liệu tham khảo [n], in/PDF gọn.
- Test: 239 pytest, 56 Node, 115 lượt Playwright.

### Giai đoạn 6 – Hoàn thiện (2026-12-02)

- **Sự cố thật phát hiện khi chạy `daily` trên GitHub và đã sửa:** (1) `git add data archive` lỗi khi `archive/` chưa tồn tại; (2) API arXiv trả 403 từ runner GitHub (và cả từ máy phát triển) nên thêm đường dự phòng bằng feed chính thức `rss.arxiv.org` (có test); `verify-sources` coi API bị chặn là cảnh báo.

- Tài liệu: `docs/agent.md`, `docs/runbook.md`, `docs/learn-from-this-project.md`, ADR-0004 (offline/tìm kiếm/PWA), ADR-0005 (chính sách chất lượng bài học); cập nhật README, CLAUDE.md, flows, sources, data-schema.
- CI: job Playwright (`e2e`) trên bản build thật; `link-check.yml` hằng tuần kiểm link và paper arXiv của bài học.
- Playwright: 22 kịch bản x 2 dự án (desktop và Pixel 5; 44 lượt chạy, 2 bỏ qua vì phím tắt chỉ cho máy tính), gồm quiz, ôn tập, lưu, xuất/nhập, phím tắt, tìm kiếm tiếng Việt, RSS, PWA offline thật, không tràn ngang.
- Lighthouse (di động mô phỏng, bản build chạy local): Hôm nay, bài học, lộ trình và ôn tập đều 100/100/100/100. Đo lần đầu cho thấy bài học 89 điểm hiệu năng (TBT 370 ms) và lỗi tương phản ở chế độ tối; đã sửa (tải Mermaid theo nhu cầu, theme mã tương phản cao, màu nhãn nháp theo chủ đề, thứ bậc tiêu đề).
- Tổng: 135 test Python, 29 test Node, 44 lượt Playwright.

### Giai đoạn 5 – Agent biên tập (2026-12-02)

- `crawler/agent/`: provider `none`/`ollama` (Ollama dùng JSON schema làm `format`), prompt `editor_v1`, chốt chặn (schema, id/slug lạ, số và URL bịa, giới hạn lần gọi), rơi về tóm tắt mặc định, giữ phần agent khi chạy lại cùng ngày.
- Bộ đánh giá 20 mục bạn chấm tay (`make agent-eval`, `make agent-eval-score`). **Chưa chạy với mô hình thật** vì máy phát triển không có Ollama.
- 27 test cho agent và đánh giá.

### Giai đoạn 4 – Dễ dùng (2026-12-01)

- PWA (manifest, icon sinh bằng Python, service worker, offline), tìm kiếm Pagefind, `/archive` và script gộp dữ liệu cũ hơn 90 ngày, `/saved`, `/settings` (lộ trình ưu tiên, giao diện, xuất/nhập JSON), `/start`, `/rss.xml`, phím tắt `j k o s / ?`.
- Telegram: `crawler/notify/telegram.py` và job `notify` (tùy chọn, cần secret); token không bao giờ ghi log.
- Sửa sau khi xem ảnh chụp thật: đường viền quiz bị cắt, thanh điều hướng điện thoại, định dạng ngày giờ.

### Giai đoạn 3 – Học (2026-12-01)

- 30 bài nháp (6 lộ trình x 5), 43 thuật ngữ, quiz, ôn tập SM-2, streak, trang lộ trình với sơ đồ Mermaid, lịch học xoay vòng (Python và TypeScript khớp nhau bằng file golden).
- Công cụ kiểm chứng: `verify-sources` (link và paper arXiv), `lessons-run` (chạy mã trong bài và so kết quả), `papers` (tìm paper mới nhất). Chúng bắt được một ngày paper ghi sai và một số liệu quy mô mô hình ghi sai.
- Subagent `lesson-writer`, `lesson-reviewer`, `source-scout`, `code-reviewer` và lệnh `/add-source`, `/add-lesson`, `/review-lessons`, `/weekly-report`.

### Giai đoạn 2 – Đủ nguồn (2026-12-01)

- Thêm Lobsters, dev.to, arXiv, HF Daily Papers và 10 feed RSS; khử trùng lặp theo tiêu đề; xếp hạng theo sở thích; bộ lọc repo rác (34 xuống 16 repo trong lần chạy thật đầu tiên); không lặp lại tin hôm trước. Xem `docs/ranking.md`.

### Giai đoạn 1 – Khung chạy được (2026-12-01)

- Crawler Python: `crawler/` với adapter Hacker News (Algolia) và GitHub Search, HTTP client có retry/backoff/`Retry-After`,
  khử trùng lặp theo URL, xếp hạng tối giản, "sao tăng nhanh" so với ngày trước, ghi JSON nguyên tử sau khi validate schema.
- `schema/daily.schema.json`, `schema/index.schema.json` sinh từ model pydantic (`make schema`).
- Site Astro: trang Hôm nay (`/`, `/today`) và Trạng thái (`/status`), mobile-first, dark mode; build được cả khi chưa có dữ liệu.
- `daily.yml` (cron 06:07 giờ VN → crawl → commit dữ liệu → build → deploy Pages) và `ci.yml` (ruff, pytest, build site).
- 32 test không gọi mạng, dùng fixture lấy từ phản hồi thật của HN và GitHub.
- `Makefile`: `setup crawl sample dev build test lint fmt schema`.
- Đã chạy thử crawler với mạng thật: HN 50 item, GitHub 34 item, file qua schema.
- Phát hiện: `httpx` không tin chứng chỉ của máy này → dùng `truststore`; lỗi chứng chỉ không retry.
- **Chưa làm / chưa kiểm tra:** `daily.yml` chưa chạy thật vì chưa push (không thể xác nhận cron, quyền ghi và deploy Pages
  cho tới lần chạy đầu trên GitHub). Chưa chạy `make dev` trên trình duyệt thật (mới kiểm tra HTML sinh ra).

### Giai đoạn 0 – Thiết kế (2026-12-01)

- Thêm `SPEC.md`, `CLAUDE.md`.
- Thêm `docs/architecture.md`, `docs/flows.md` (6 luồng), `docs/data-schema.md`, `docs/sources.md` (đã kiểm tra nguồn ngày 2026-12-01).
- Thêm ADR-0001 (stack và hosting), ADR-0002 (provider agent), ADR-0003 (chọn và bỏ nguồn).
- Phát hiện khi kiểm tra: **GitHub Models đã ngừng từ 2026-07-30** → agent chỉ chạy local bằng Ollama;
  Anthropic và Meta AI không có RSS chính thức → bỏ.
