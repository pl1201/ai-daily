# Học từ chính dự án này

Mỗi mục: công nghệ là gì (ngắn), tài liệu gốc, và **đoạn code nào trong repo nên đọc**. Thứ tự gợi ý: đi từ luồng dữ liệu tới giao diện.

## Mục lục

1. [GitHub Actions và cron](#1-github-actions-và-cron)
2. [GitHub Pages](#2-github-pages)
3. [HTTP bền bỉ: retry, backoff, rate limit](#3-http-bền-bỉ-retry-backoff-rate-limit)
4. [JSON Schema và pydantic](#4-json-schema-và-pydantic)
5. [Khử trùng lặp và xếp hạng](#5-khử-trùng-lặp-và-xếp-hạng)
6. [Agent có chốt chặn](#6-agent-có-chốt-chặn)
7. [Astro, content collections, Markdown](#7-astro-content-collections-markdown)
8. [PWA và service worker](#8-pwa-và-service-worker)
9. [Pagefind](#9-pagefind)
10. [SM-2 và flashcard](#10-sm-2-và-flashcard)
11. [localStorage và sao lưu tiến độ](#11-localstorage-và-sao-lưu-tiến-độ)
12. [Kiểm thử](#12-kiểm-thử)
13. [Telegram Bot API](#13-telegram-bot-api)
14. [Công cụ phát triển: uv, ruff, truststore](#14-công-cụ-phát-triển-uv-ruff-truststore)
15. [Dùng Claude Code: subagent và slash command](#15-dùng-claude-code-subagent-và-slash-command)
16. [Mô phỏng Monte Carlo để kiểm chứng đáp án](#16-mô-phỏng-monte-carlo-để-kiểm-chứng-đáp-án)
17. [Hai phiên bản của cùng một thuật toán](#17-hai-phiên-bản-của-cùng-một-thuật-toán)
18. [Mã hóa phía trình duyệt và gộp dữ liệu](#18-mã-hóa-phía-trình-duyệt-và-gộp-dữ-liệu)

## 1. GitHub Actions và cron

**Là gì.** Hệ thống chạy workflow theo sự kiện hoặc lịch. `schedule` dùng cú pháp cron theo UTC, chạy trên nhánh mặc định, có thể trễ hoặc bị bỏ khi tải cao (nhất là đầu giờ) và bị tự tắt sau 60 ngày repo public không hoạt động. Commit bằng `GITHUB_TOKEN` không kích hoạt workflow khác.
**Tài liệu:** [GitHub Actions](https://docs.github.com/en/actions) · [Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [Security hardening](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
**Đọc:** [`.github/workflows/daily.yml`](../.github/workflows/daily.yml) (job `needs`, `permissions` theo job, `concurrency`, `timeout-minutes`, bước commit có `pull --rebase`), [`ci.yml`](../.github/workflows/ci.yml), [`link-check.yml`](../.github/workflows/link-check.yml). Bài học: [CI/CD với GitHub Actions](../lessons/devops-sre/ci-cd-github-actions-deploy.md).

## 2. GitHub Pages

**Là gì.** Host tĩnh miễn phí cho repo public (gói Free); deploy bằng workflow thì không bị trần 10 build/giờ.
**Tài liệu:** [GitHub Pages](https://docs.github.com/en/pages) · [Giới hạn của Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
**Đọc:** job `build` và `deploy` trong `daily.yml`; `base` trong [`site/astro.config.mjs`](../site/astro.config.mjs).

## 3. HTTP bền bỉ: retry, backoff, rate limit

**Là gì.** Gọi mạng phải chịu lỗi tạm thời: thử lại với độ trễ tăng dần có ngẫu nhiên (jitter), tôn trọng `Retry-After`, không retry lỗi vô nghĩa (4xx, lỗi chứng chỉ), và gọi thưa theo giới hạn của nguồn.
**Tài liệu:** [HTTPX](https://www.python-httpx.org/) · [giới hạn từng nguồn](sources.md)
**Đọc:** [`crawler/http.py`](../crawler/http.py), [`tests/test_http.py`](../tests/test_http.py), độ trễ giữa request ở [`adapters/github.py`](../crawler/adapters/github.py), một request duy nhất cho arXiv ở [`adapters/arxiv.py`](../crawler/adapters/arxiv.py).

## 4. JSON Schema và pydantic

**Là gì.** JSON Schema mô tả hình dạng dữ liệu; pydantic định nghĩa mô hình bằng kiểu Python và sinh ra schema. Ở đây model là nguồn sự thật, schema được sinh ra và test bắt khi hai bên lệch; file chỉ được ghi sau khi qua schema, và ghi nguyên tử.
**Tài liệu:** [JSON Schema](https://json-schema.org/) · [Pydantic](https://docs.pydantic.dev/)
**Đọc:** [`crawler/models.py`](../crawler/models.py), [`crawler/schema_gen.py`](../crawler/schema_gen.py), [`crawler/storage.py`](../crawler/storage.py), [`tests/test_schema.py`](../tests/test_schema.py), [data-schema.md](data-schema.md).

## 5. Khử trùng lặp và xếp hạng

**Là gì.** Chuẩn hóa URL, độ tương đồng Jaccard trên token tiêu đề, chuẩn hóa điểm bằng logarit trong từng nguồn, phân rã độ mới theo nửa đời, khớp từ khóa có trọng số, và bộ lọc heuristic cho repo rác.
**Tài liệu:** [ranking.md](ranking.md) (có ví dụ tính tay khớp với test).
**Đọc:** [`pipeline/dedupe.py`](../crawler/pipeline/dedupe.py), [`pipeline/rank.py`](../crawler/pipeline/rank.py), `suspicion()` trong [`adapters/github.py`](../crawler/adapters/github.py), [`tests/test_pipeline.py`](../tests/test_pipeline.py).

## 6. Agent có chốt chặn

**Là gì.** Dùng LLM mà không tin nó: ràng buộc đầu ra bằng schema, xác thực từng phần, loại thứ bịa (số, URL, id, slug lạ), có giới hạn lần gọi, và luôn có đường lui về dữ liệu mặc định.
**Tài liệu:** [agent.md](agent.md) · [Ollama API](https://github.com/ollama/ollama/blob/main/docs/api.md) · bài học [Đầu ra có cấu trúc](../lessons/llm-engineering/structured-outputs-constrained-decoding.md) và [Prompt injection](../lessons/llm-engineering/prompt-injection-and-agent-security.md).
**Đọc:** [`agent/editor.py`](../crawler/agent/editor.py) (`validate_output`), [`agent/providers.py`](../crawler/agent/providers.py), [`tests/test_agent.py`](../tests/test_agent.py), [`agent/evaluate.py`](../crawler/agent/evaluate.py).

## 7. Astro, content collections, Markdown

**Là gì.** Framework tạo site tĩnh, gần như không gửi JavaScript mặc định. Content collections nạp Markdown có front-matter từ thư mục ngoài (`lessons/`, `glossary/`) và render; plugin remark tự viết xử lý Mermaid và link nội bộ có `base`.
**Tài liệu:** [Astro](https://docs.astro.build/) · [Mermaid](https://mermaid.js.org/)
**Đọc:** [`site/src/content.config.ts`](../site/src/content.config.ts), [`site/plugins/`](../site/plugins/), [`site/src/pages/lesson/[...slug].astro`](../site/src/pages/lesson/%5B...slug%5D.astro), [`site/src/components/Quiz.astro`](../site/src/components/Quiz.astro), [`site/src/lib/data.ts`](../site/src/lib/data.ts).

## 8. PWA và service worker

**Là gì.** Web app cài được lên màn hình chính: manifest mô tả ứng dụng, service worker chặn request để cache (offline). Chiến lược dùng ở đây: HTML mạng-trước, tài nguyên stale-while-revalidate, nạp sẵn bài học của ngày.
**Tài liệu:** [Service Worker API (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API) · [Web app manifest (MDN)](https://developer.mozilla.org/en-US/docs/Web/Manifest) · [ADR-0004](decisions/ADR-0004-offline-search-pwa.md)
**Đọc:** [`site/src/pages/sw.js.ts`](../site/src/pages/sw.js.ts), [`manifest.webmanifest.ts`](../site/src/pages/manifest.webmanifest.ts), [`scripts/make_icons.py`](../scripts/make_icons.py), đăng ký trong [`Base.astro`](../site/src/layouts/Base.astro), test offline trong [`site/e2e/smoke.spec.ts`](../site/e2e/smoke.spec.ts).

## 9. Pagefind

**Là gì.** Tìm kiếm toàn văn chạy phía trình duyệt; chỉ mục sinh lúc build và tải theo mảnh nhỏ nên không cần server.
**Tài liệu:** [Pagefind](https://pagefind.app/)
**Đọc:** `"build": "astro build && pagefind --site dist"` trong [`site/package.json`](../site/package.json), thuộc tính `data-pagefind-body` trong [`Base.astro`](../site/src/layouts/Base.astro), [`site/src/pages/search.astro`](../site/src/pages/search.astro).

## 10. SM-2 và flashcard

**Là gì.** Thuật toán lặp lại ngắt quãng đơn giản: mỗi thẻ có hệ số dễ (`ease`), khoảng cách (`interval`) và ngày đến hạn; trả lời đạt thì khoảng cách tăng (1, 6, rồi nhân `ease`), quên thì quay lại 1 ngày.
**Tài liệu:** [Mô tả gốc của SM-2](https://super-memory.com/english/ol/sm2.htm) · sơ đồ trạng thái trong [flows.md](flows.md) mục 4.4.
**Đọc:** [`site/src/lib/sm2.ts`](../site/src/lib/sm2.ts), [`streak.ts`](../site/src/lib/streak.ts), [`site/tests/sm2.test.ts`](../site/tests/sm2.test.ts) (có ví dụ tính tay), [`site/src/pages/review.astro`](../site/src/pages/review.astro).

## 11. localStorage và sao lưu tiến độ

**Là gì.** Trạng thái cá nhân (đã đọc, đã lưu, thẻ ôn tập, streak, cài đặt) nằm trong trình duyệt: không đăng nhập, không backend. Mọi truy cập bọc try/catch; dữ liệu nhập vào được chuẩn hóa và có phiên bản.
**Tài liệu:** [Web Storage (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/Web_Storage_API)
**Đọc:** [`site/src/lib/state.ts`](../site/src/lib/state.ts), [`site/tests/streak-state.test.ts`](../site/tests/streak-state.test.ts), [`site/src/pages/settings.astro`](../site/src/pages/settings.astro).

## 12. Kiểm thử

**Là gì.** Test không gọi mạng nhờ fixture lấy từ phản hồi thật; test hàm thuần bằng `node --test` (Node 24 chạy TypeScript trực tiếp); test trình duyệt bằng Playwright trên bản build thật.
**Tài liệu:** [pytest](https://docs.pytest.org/) · [Playwright](https://playwright.dev/) · [`node:test`](https://nodejs.org/api/test.html)
**Đọc:** [`tests/routing.py`](../tests/routing.py) (định tuyến request tới fixture), [`tests/conftest.py`](../tests/conftest.py), file golden dùng chung Python/TypeScript [`tests/golden/schedule.json`](../tests/golden/schedule.json), [`site/playwright.config.ts`](../site/playwright.config.ts).

## 13. Telegram Bot API

**Là gì.** API HTTP để bot gửi tin. `sendMessage` bắt buộc `text` 1-4096 ký tự; dùng `parse_mode: HTML` nên phải escape; bị 429 thì chờ `retry_after`.
**Tài liệu:** [Bot API](https://core.telegram.org/bots/api#sendmessage) · [Bots FAQ](https://core.telegram.org/bots/faq)
**Đọc:** [`crawler/notify/telegram.py`](../crawler/notify/telegram.py), [`tests/test_notify.py`](../tests/test_notify.py) (có test token không bị ghi log).

## 14. Công cụ phát triển: uv, ruff, truststore

**Là gì.** `uv` quản lý Python và khóa phụ thuộc; `ruff` lint và format (kể cả mã Python trong Markdown); `truststore` cho `httpx` dùng kho chứng chỉ của hệ điều hành.
**Tài liệu:** [uv](https://docs.astral.sh/uv/) · [ruff](https://docs.astral.sh/ruff/) · [truststore](https://truststore.readthedocs.io/)
**Đọc:** [`pyproject.toml`](../pyproject.toml), [`Makefile`](../Makefile), mục "Sự cố môi trường local" trong [runbook.md](runbook.md).

## 15. Dùng Claude Code: subagent và slash command

**Là gì.** Subagent là trợ lý chuyên biệt với danh sách công cụ bị giới hạn (reviewer chỉ đọc); slash command là prompt dùng lại được.
**Tài liệu:** [Subagents](https://code.claude.com/docs/en/sub-agents) · [Skills và commands](https://code.claude.com/docs/en/skills)
**Đọc:** [`.claude/agents/`](../.claude/agents/), [`.claude/commands/`](../.claude/commands/), [lessons-guide.md](lessons-guide.md).

## 16. Mô phỏng Monte Carlo để kiểm chứng đáp án

**Là gì.** Thay vì tin vào phép tính tay, chạy thí nghiệm ngẫu nhiên đủ lớn rồi so với đáp án. Ước lượng $\hat p$ của một xác suất có sai số chuẩn $\sqrt{\hat p(1-\hat p)/n}$; đáp án đúng nằm trong vòng 4 sai số chuẩn gần như chắc chắn. Seed cố định theo tên bài nên kết quả tái lập được và CI không "chập chờn".
**Điều cần nhớ.** Mô phỏng chỉ chứng minh *đáp án số*, không chứng minh lập luận; nó phải mô phỏng *đúng quá trình trong đề*, không chỉ tính lại công thức; và phải đủ chính xác (ở đây sai số chuẩn ≤ 2% đáp án) để bắt được đáp án sai vài phần trăm. Đã có test cố tình đổi đáp án 4% để chứng minh bộ kiểm tra bắt được.
**Tài liệu:** [NumPy Generator](https://numpy.org/doc/stable/reference/random/generator.html) · bài [Giải nhanh xác suất phỏng vấn](../lessons/quant-probability/ky-thuat-giai-nhanh.md)
**Đọc:** [`crawler/quant_sim.py`](../crawler/quant_sim.py), một cặp bài/script như [`quant/problems/hht-truoc-thh.md`](../quant/problems/hht-truoc-thh.md) và `hht-truoc-thh_sim.py`, [`tests/test_quant.py`](../tests/test_quant.py).

## 17. Hai phiên bản của cùng một thuật toán

**Là gì.** Lộ trình Quant (việc tối nay, mốc gần nhất, bài của ngày) được tính ở Python (tin Telegram) *và* TypeScript (trang web). Để hai bản không lệch nhau, một file golden `tests/golden/quant_plan.json` do Python sinh ra và test TypeScript đọc lại: ngày đầu, ngày cuối, ngày đúng mốc, ngày ngoài lộ trình đều được so.
**Đọc:** [`crawler/quant.py`](../crawler/quant.py), [`site/src/lib/quant-plan.ts`](../site/src/lib/quant-plan.ts), [`site/tests/quant-plan.test.ts`](../site/tests/quant-plan.test.ts).

## 18. Mã hóa phía trình duyệt và gộp dữ liệu

**Là gì.** Muốn đồng bộ giữa các thiết bị mà không có máy chủ riêng, ta dùng nơi lưu trữ của bên thứ ba (một Gist) nhưng **mã hóa trước khi tải lên**, để bên đó chỉ thấy dữ liệu vô nghĩa. Mật khẩu đi qua PBKDF2 (làm chậm đoán mật khẩu) ra khóa AES-GCM (mã hóa có xác thực: sửa một bit là giải mã lỗi). Khi hai thiết bị cùng sửa, ta **gộp theo hợp**: phép gộp phải giao hoán và lũy đẳng (gộp hai lần không đổi gì), và test kiểm đúng các tính chất đó.
**Điều cần nhớ.** Gist "bí mật" không riêng tư. `localStorage` dùng chung cho cả origin nên token mặc định chỉ để ở `sessionStorage`. Gộp theo hợp không lan truyền được thao tác xóa; muốn vậy cần "bia mộ" (tombstone), một đánh đổi đã ghi trong ADR-0008.
**Tài liệu:** [Web Crypto (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/Web_Crypto_API) · [REST API Gists](https://docs.github.com/en/rest/gists/gists)
**Đọc:** [`site/src/lib/sync-crypto.ts`](../site/src/lib/sync-crypto.ts), [`sync.ts`](../site/src/lib/sync.ts), [`site/tests/sync.test.ts`](../site/tests/sync.test.ts) (Gist giả trong bộ nhớ), [`site/e2e/ops.spec.ts`](../site/e2e/ops.spec.ts).
