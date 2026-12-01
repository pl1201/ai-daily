# Học mỗi ngày – đặc tả dự án cho Claude Code

> **Cách dùng file này:** đặt file ở gốc repo với tên `SPEC.md`, mở Claude Code ở Plan mode và gõ:
> "Đọc SPEC.md, làm đúng mục 3 'Cách làm việc với tôi'. Bắt đầu từ Giai đoạn 0."

---

## 1. Mục tiêu và những gì KHÔNG làm

**Mục tiêu.** Một website cá nhân tự cập nhật mỗi sáng, vừa là bản tin vừa là nơi học có hệ thống:

1. Tin dev và AI đáng đọc trong 24 giờ qua
2. Repo GitHub mới và đang lên nhanh
3. Paper AI mới
4. Một bài học AI hoặc Ops mỗi ngày, đủ sâu để đọc và hiểu thật, kèm quiz và ôn tập lặp lại
5. Bản thân dự án cũng là tài liệu học: mọi luồng, quyết định và công nghệ đều được giải thích trong `docs/`

**Không làm:**

- Không backend, không database, không đăng nhập
- Không dịch vụ trả phí, không thứ gì cần thẻ thanh toán
- Không scrape HTML, không chép toàn văn bài viết có bản quyền; luôn link về bài gốc
- Không tự bịa nội dung: mọi khẳng định trong bài học phải có nguồn

## 2. Bối cảnh của tôi

- AI Engineer ở Hà Nội. Quan tâm: LLM, đánh giá model, tối ưu inference (quantization, speculative
  decoding), RAG, agent, MLOps/DevOps, quant finance.
- Máy cá nhân có GPU tối đa 8GB VRAM. Không dùng được cloud trả phí, nên mọi thứ chạy trên
  GitHub Actions + GitHub Pages, miễn phí.
- Đọc chủ yếu trên điện thoại buổi sáng, 15–20 phút. Giao diện tiếng Việt; tiêu đề bài gốc giữ tiếng Anh.
- Cách học tôi muốn: bỏ qua kiến thức quá cơ bản, đi vào phần ứng dụng và hiểu bản chất;
  sau mỗi bài có danh sách paper đọc thêm, **mới nhất xếp trước**.

## 3. Cách làm việc với tôi (bắt buộc)

1. **Tài liệu trước, code sau.** Giai đoạn 0 chỉ viết tài liệu thiết kế (mục 4, 5, 11) và đưa tôi duyệt.
2. **Kiểm tra nguồn trước khi dùng.** Với mỗi nguồn dữ liệu và mỗi dịch vụ miễn phí (GitHub Models,
   Telegram Bot API…): đọc tài liệu HIỆN HÀNH, ghi endpoint, giới hạn request, điều khoản, ngày kiểm tra
   vào `docs/sources.md`. Thứ gì không còn miễn phí hoặc cấm dùng tự động thì báo tôi và bỏ.
3. **Làm theo giai đoạn (mục 14).** Hết mỗi giai đoạn: chạy test, cập nhật tài liệu liên quan,
   commit, rồi tóm tắt cho tôi: đã làm gì, tôi tự kiểm tra bằng cách nào, còn rủi ro gì.
4. **Quyết định có nhiều hướng thì hỏi tôi.** Quyết định lớn đã chốt thì ghi thành ADR trong `docs/decisions/`.
5. **Không commit secret.** Khóa API và token đi qua GitHub Secrets hoặc `.env` (có `.env.example`).
6. Bắt đầu bằng việc hỏi tôi tên tài khoản GitHub và tên repo.

## 4. Thiết kế luồng (vẽ bằng Mermaid trong `docs/flows.md`)

Mỗi luồng gồm: sơ đồ Mermaid, giải thích từng bước bằng 1–2 câu, và file code nào thực hiện bước đó
(cập nhật đường dẫn file khi code xong). GitHub tự hiển thị Mermaid, nên đọc ngay trên repo được.

**4.1 Luồng dữ liệu hằng ngày.** Khung tham khảo, Claude Code chỉnh theo thiết kế thật:

```mermaid
flowchart LR
  cron[GitHub Actions cron 06:00 VN] --> fetch[Adapters lấy dữ liệu từng nguồn]
  fetch --> norm[Chuẩn hóa item]
  norm --> dedupe[Khử trùng lặp]
  dedupe --> rank[Xếp hạng theo sở thích]
  rank --> agent{Agent biên tập bật?}
  agent -- có --> edit[Viết 'Vì sao đáng đọc', gắn bài học liên quan]
  agent -- không --> json
  edit --> json[Ghi data/YYYY-MM-DD.json + kiểm tra schema]
  json --> commit[Commit dữ liệu]
  commit --> build[Build Astro + Pagefind]
  build --> deploy[Deploy GitHub Pages]
  deploy --> notify[Gửi Telegram buổi sáng, tùy chọn]
```

**4.2 Sequence diagram của workflow `daily.yml`:** Actions → adapters → processor → agent (tùy chọn)
→ storage → build → deploy → notify, có cả nhánh lỗi.

**4.3 Luồng người dùng buổi sáng:** mở từ tin nhắn Telegram hoặc icon trên màn hình chính →
trang Hôm nay → đọc bài học → làm quiz → lướt tin → lưu hoặc đánh dấu đã đọc.

**4.4 Luồng học:** bài học → quiz → câu sai vào hàng ôn tập (SM-2) → ngày ôn tới hạn → streak.
Vẽ thêm sơ đồ trạng thái của một thẻ flashcard (mới, đang học, ôn tập, thuộc).

**4.5 Luồng lỗi:** một nguồn lỗi → retry có backoff → bỏ qua và ghi log; agent lỗi → dùng tóm tắt
mặc định; tất cả nguồn lỗi → workflow fail để GitHub gửi email; build lỗi → giữ bản deploy cũ.

**4.6 Luồng thêm nội dung:** thêm một nguồn mới (template adapter → fixture → test → đăng ký);
thêm một bài học (agent viết nháp → agent review → tôi duyệt → bỏ nhãn draft).

## 5. Kiến trúc và cấu trúc thư mục

- **Crawler:** Python 3.12 (httpx, feedparser, pydantic), quản lý bằng uv. Chạy bằng GitHub Actions
  cron 23:00 UTC (06:00 giờ Việt Nam), có `workflow_dispatch` để chạy tay một ngày bất kỳ.
- **Dữ liệu:** `data/YYYY-MM-DD.json` và `data/index.json`, commit vào repo để lưu lịch sử và giữ repo
  có hoạt động (GitHub tắt workflow theo lịch ở repo không hoạt động lâu ngày; kiểm tra quy định hiện hành).
- **Web:** Astro (static), đọc JSON lúc build, tìm kiếm bằng Pagefind, deploy GitHub Pages.
- **Trạng thái cá nhân** (đã đọc, đã lưu, streak, flashcard): localStorage, có export/import JSON.

Cấu trúc đề xuất (Claude Code được điều chỉnh, ghi lý do vào ADR):

```
.
├── SPEC.md                    # file này
├── CLAUDE.md                  # quy ước cho Claude Code
├── README.md
├── CHANGELOG.md
├── Makefile                   # setup, crawl, dev, test, lint, review-lessons
├── .env.example
├── .claude/
│   ├── agents/                # subagent khi phát triển (mục 8.2)
│   └── commands/              # slash command (mục 8.2)
├── .github/workflows/         # daily.yml, ci.yml, link-check.yml
├── config/
│   ├── sources.yaml           # bật/tắt nguồn, giới hạn số item
│   └── interests.yaml         # từ khóa ưu tiên và trọng số
├── crawler/
│   ├── adapters/              # mỗi nguồn một file
│   ├── pipeline/              # normalize, dedupe, rank
│   ├── agent/                 # agent biên tập (mục 8.1)
│   └── notify/                # Telegram
├── schema/                    # JSON Schema cho dữ liệu và output của agent
├── data/                      # dữ liệu theo ngày
├── archive/                   # dữ liệu cũ hơn 90 ngày, đã gộp
├── lessons/<track>/           # bài học markdown
├── glossary/                  # thuật ngữ, mỗi thuật ngữ một file
├── site/                      # Astro
├── tests/                     # pytest + fixtures, Playwright smoke test
└── docs/                      # tài liệu (mục 11)
```

## 6. Nguồn dữ liệu

Mỗi nguồn là một adapter riêng, cùng một interface. Một nguồn lỗi không làm hỏng cả lần chạy.

| Nhóm | Nguồn | Lấy gì |
| --- | --- | --- |
| Tin dev | Hacker News (API chính thức hoặc Algolia) | Top 24 giờ theo điểm |
| Tin dev | Lobsters (RSS), dev.to API | Bài mới, tag: ai, machinelearning, devops, python |
| Tin AI | RSS blog chính thức: OpenAI, Anthropic, Google DeepMind, Meta AI, Hugging Face, PyTorch… | Bài mới; nguồn không có RSS thì bỏ |
| GitHub | GitHub Search API (dùng `GITHUB_TOKEN` của Actions) | Repo tạo trong 7 ngày, sắp theo sao, theo topic llm, machine-learning, mlops, devops, inference; mục "tăng sao nhanh" bằng cách so sao giữa các ngày đã lưu |
| Paper | arXiv API (cs.CL, cs.LG, cs.AI), Hugging Face Daily Papers | Paper mới, tôn trọng giới hạn tần suất của arXiv |

`docs/sources.md` có một bảng: tên nguồn, endpoint, cần xác thực không, giới hạn request,
điều khoản liên quan, ngày kiểm tra gần nhất, adapter tương ứng.

## 7. Xử lý dữ liệu

- **Chuẩn hóa** mỗi item: id, title, url, source, category, published_at, score, tags, summary (tối đa 2 câu),
  related_lessons, related_terms.
- **Khử trùng lặp** theo URL đã chuẩn hóa và tiêu đề gần giống. Bài HN trỏ tới repo GitHub thì gộp làm một.
- **Xếp hạng:** điểm nguồn (HN points, sao GitHub, upvote HF) đã chuẩn hóa + độ mới + khớp từ khóa trong
  `config/interests.yaml`. Mỗi mục tối đa 10–15 item. Công thức và một ví dụ tính tay ghi trong `docs/ranking.md`.
- **Liên kết kiến thức:** item có tag trùng với bài học hoặc thuật ngữ thì hiện link "Học thêm: …".
- **Tóm tắt mặc định** lấy từ mô tả hoặc abstract có sẵn. Không tải toàn văn.

## 8. Agent

### 8.1 Agent biên tập trong sản phẩm (tùy chọn, mặc định TẮT)

Mỗi sáng, sau bước xếp hạng, agent:

1. Viết 3 dòng "Sáng nay có gì" cho đầu trang
2. Viết một dòng "Vì sao đáng đọc" cho các item nổi bật
3. Gắn item với bài học hoặc thuật ngữ liên quan có sẵn trong repo

Quy tắc:

- Chỉ dựa trên tiêu đề, mô tả, abstract đã lấy được; không bịa số liệu hay chi tiết.
- Output là JSON theo schema trong `schema/agent_output.json`, validate trước khi ghi. Sai schema
  hoặc lỗi gọi model thì bỏ qua, dùng tóm tắt mặc định.
- Provider là interface đổi được bằng biến môi trường. Ưu tiên lựa chọn miễn phí, không cần thẻ:
  GitHub Models gọi từ Actions (nếu còn gói miễn phí, kiểm tra trước) hoặc Ollama khi chạy `make crawl`
  trên máy tôi. Có giới hạn số lần gọi mỗi ngày.
- Prompt của agent nằm trong file riêng, có version, mô tả trong `docs/agent.md`.
- Đánh giá nhỏ: 20 item mẫu tôi chấm tay (đúng ý, không bịa, có ích), script so output của agent với
  nhãn của tôi và in tỉ lệ đạt. Chạy lại mỗi khi đổi prompt hoặc model.

### 8.2 Agent khi phát triển (Claude Code)

Tạo subagent trong `.claude/agents/` và slash command trong `.claude/commands/`, theo định dạng hiện hành
trong tài liệu Claude Code (kiểm tra trước khi tạo):

| Subagent | Việc | Giới hạn |
| --- | --- | --- |
| `source-scout` | Kiểm tra tài liệu API và điều khoản của một nguồn, cập nhật `docs/sources.md` | Chỉ đọc web và sửa tài liệu |
| `lesson-writer` | Viết bài học theo template mục 9, bắt buộc nguồn chính thức, paper mới nhất trước | Luôn để `status: draft` |
| `lesson-reviewer` | Đọc độc lập bài nháp, đối chiếu từng khẳng định với nguồn, liệt kê chỗ sai, thiếu, lỗi thời | Chỉ báo cáo, không tự sửa |
| `code-reviewer` | Review diff cuối mỗi giai đoạn: lỗi, test thiếu, vi phạm quy tắc trong CLAUDE.md | Chỉ báo cáo |

Slash command: `/add-source <tên>`, `/add-lesson <track> <chủ đề>`, `/review-lessons`, `/weekly-report`
(tóm tắt tuần: số ngày chạy thành công, nguồn lỗi, streak, bài đã học).

## 9. Bài học mỗi ngày (phần quan trọng nhất)

**Các track:** AI/ML nền tảng (mức ứng dụng, không dạy lại từ đầu), LLM engineering, Đánh giá và thống kê,
Tối ưu inference, MLOps, DevOps/SRE (Docker, Kubernetes, CI/CD, monitoring), Linux và networking.

**Template mỗi bài** (`lessons/<track>/<slug>.md`, đọc 8–12 phút):

- Front-matter: title, track, level, prerequisites, est_minutes, tags, sources (BẮT BUỘC),
  quiz (3 câu trắc nghiệm có giải thích), status (draft / reviewed), last_verified
- Mục trong bài:
  1. Vì sao cần biết (1 đoạn, gắn với việc thật)
  2. Trực giác (giải thích bằng ví dụ, không công thức)
  3. Cơ chế chi tiết (công thức, sơ đồ Mermaid nếu có luồng)
  4. Ví dụ chạy được (code hoặc lệnh ngắn, chạy được trên máy 8GB VRAM hoặc CPU)
  5. Trong production (cách dùng thật, đánh đổi, chi phí)
  6. Lỗi hay gặp
  7. Câu hỏi phỏng vấn thường gặp (2–3 câu, có gợi ý trả lời)
  8. Đọc thêm: tài liệu chính thức, rồi paper **mới nhất xếp trước**

**Quy trình:** `lesson-writer` viết nháp → `lesson-reviewer` báo lỗi → sửa → tôi duyệt → `status: reviewed`.
Trang web hiện nhãn "Bản nháp" cho bài chưa duyệt.

**Nội dung ban đầu:** 30 bài (5 bài cho mỗi track, trừ Linux) và 40 thuật ngữ trong `glossary/`.

**Lịch học:** mỗi ngày một bài, xoay vòng track; trong Cài đặt có thể chọn track ưu tiên.
Mỗi track có trang lộ trình với sơ đồ Mermaid thể hiện thứ tự và bài tiên quyết.

**Ôn tập:** câu quiz trả lời sai vào hàng ôn tập SM-2 đơn giản. Streak đếm số ngày liên tiếp hoàn thành
bài học và quiz.

## 10. Dễ mở, dễ dùng

**Mở hằng ngày:**

- PWA: cài được lên màn hình chính điện thoại (Android và iOS), có icon, mở offline được trang Hôm nay
  và bài học của ngày đó.
- Thông báo buổi sáng (tùy chọn, miễn phí): Telegram bot gửi tin lúc 06:15 gồm link trang, tên bài học
  hôm nay và 3 tin nổi bật. Token qua GitHub Secrets.
- Đường dẫn ngắn và cố định: `/`, `/today`, `/lesson`, `/review`, `/saved`, `/archive/YYYY-MM-DD`.
- Phím tắt trên máy tính: `j`/`k` chuyển item, `o` mở, `s` lưu, `/` tìm kiếm, `?` xem danh sách phím tắt.
- Trang "Bắt đầu ở đây": cách dùng trong 1 phút.
- Trang `/status`: lần chạy gần nhất, số item theo nguồn, nguồn lỗi.

**Mở dự án để phát triển:**

- `make setup` cài mọi thứ bằng một lệnh; `make dev` chạy site local với dữ liệu mẫu, không cần mạng.
- README có phần "Chạy thử trong 5 phút".
- Có `.env.example` liệt kê mọi biến môi trường và ý nghĩa.

**Giao diện:** mobile-first, dark mode, cỡ chữ dễ đọc, tải nhanh (Lighthouse từ 90 trở lên), xuất RSS của chính trang.

## 11. Tài liệu `.md` (để đọc và hiểu toàn bộ dự án)

Mỗi tài liệu viết ngắn, có mục lục, có sơ đồ khi cần, link tới file code liên quan.

| File | Nội dung |
| --- | --- |
| `README.md` | Dự án là gì, ảnh chụp màn hình, link site, chạy thử 5 phút, mục lục tài liệu |
| `CLAUDE.md` | Lệnh chạy, cấu trúc, quy tắc nguồn, quy tắc bài học, những việc KHÔNG được làm |
| `docs/architecture.md` | Sơ đồ thành phần, vai trò từng phần, lý do chọn công nghệ |
| `docs/flows.md` | Toàn bộ luồng ở mục 4 |
| `docs/data-schema.md` | Giải thích từng trường, link tới file trong `schema/` |
| `docs/sources.md` | Bảng nguồn ở mục 6, ngày kiểm tra |
| `docs/ranking.md` | Công thức xếp hạng và ví dụ tính tay |
| `docs/agent.md` | Prompt, schema output, guardrail, cách đánh giá agent |
| `docs/lessons-guide.md` | Template bài học, quy trình viết và review |
| `docs/runbook.md` | Workflow fail thì làm gì, chạy lại một ngày, đổi token, thêm hoặc tắt nguồn |
| `docs/decisions/ADR-*.md` | Mỗi quyết định lớn: bối cảnh, các lựa chọn, quyết định, hệ quả |
| `docs/learn-from-this-project.md` | Mỗi công nghệ trong dự án (GitHub Actions, cron, Astro, PWA, service worker, Pagefind, SM-2, rate limiting, JSON Schema, khử trùng lặp, agent có guardrail): giải thích ngắn, link tài liệu gốc, đoạn code nào trong repo nên đọc |
| `CHANGELOG.md` | Thay đổi theo từng giai đoạn |

## 12. Vận hành

- `daily.yml`: crawl → kiểm tra schema → agent (nếu bật) → commit dữ liệu → build → deploy → thông báo.
- `ci.yml`: ruff, pytest, build site cho mỗi push và PR.
- `link-check.yml` chạy hằng tuần: kiểm tra link trong `sources` của bài học, báo link chết.
- Log mỗi lần chạy: số item theo nguồn, nguồn lỗi, số lần gọi agent. Tất cả nguồn lỗi thì workflow fail.
- Retry có backoff, cache trong lần chạy, tôn trọng rate limit và robots.txt, User-Agent ghi tên dự án.
- Giữ dữ liệu chi tiết 90 ngày; cũ hơn gộp vào `archive/`.

## 13. Kiểm thử

- Test từng adapter bằng fixture đã lưu sẵn (không gọi mạng trong test).
- Test khử trùng lặp, xếp hạng, lịch bài học, SM-2, streak, JSON Schema, output của agent (kể cả khi
  agent trả về rác thì vẫn rơi về tóm tắt mặc định).
- Playwright smoke test cho các luồng chính: mở Hôm nay, làm quiz, lưu item, export/import.
- Lệnh: `make test`, `make lint`, `make crawl`, `make dev`.

## 14. Các giai đoạn

0. **Thiết kế:** `docs/architecture.md`, `docs/flows.md` (đủ 6 luồng), `docs/data-schema.md`,
   `docs/sources.md` (đã kiểm tra nguồn), `CLAUDE.md`, ADR đầu tiên. Chờ tôi duyệt.
1. **Khung chạy được:** 2 nguồn (Hacker News, GitHub), trang Hôm nay tối giản, `daily.yml`, deploy Pages.
2. **Đủ nguồn:** các nguồn còn lại, khử trùng lặp, xếp hạng, `/status`.
3. **Học:** bài học, quiz, streak, flashcard, glossary, trang lộ trình theo track; subagent `lesson-writer`
   và `lesson-reviewer`; 30 bài và 40 thuật ngữ ở trạng thái draft.
4. **Dễ dùng:** PWA, Telegram, phím tắt, tìm kiếm, lưu trữ, RSS, cài đặt, trang "Bắt đầu ở đây".
5. **Agent biên tập:** provider, schema, guardrail, bộ đánh giá 20 item.
6. **Hoàn thiện:** đủ tài liệu ở mục 11, `learn-from-this-project.md`, Playwright, link-check, CHANGELOG.

## 15. Định nghĩa "xong"

- Workflow tự chạy 3 sáng liên tiếp không lỗi, trang có dữ liệu mới mỗi ngày.
- Cài được PWA lên điện thoại; tin Telegram đến mỗi sáng (nếu bật).
- `make test` xanh, Playwright smoke test qua.
- Đọc `docs/` là hiểu được toàn bộ hệ thống mà không cần đọc code trước.
- Chi phí 0 đồng, không cần thẻ.
