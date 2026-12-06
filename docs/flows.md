# Các luồng của hệ thống

> Trạng thái: **thiết kế (Giai đoạn 0)**. Cột "File" là đường dẫn dự kiến; cập nhật khi code xong.
> GitHub hiển thị Mermaid trực tiếp, đọc được ngay trên repo.

## Mục lục

- [4.1 Luồng dữ liệu hằng ngày](#41-luồng-dữ-liệu-hằng-ngày)
- [4.2 Sequence diagram của `daily.yml`](#42-sequence-diagram-của-dailyyml)
- [4.3 Luồng người dùng buổi sáng](#43-luồng-người-dùng-buổi-sáng)
- [4.4 Luồng học và ôn tập](#44-luồng-học-và-ôn-tập)
- [4.5 Luồng lỗi](#45-luồng-lỗi)
- [4.6 Luồng thêm nội dung](#46-luồng-thêm-nội-dung)
- [4.7 Luồng ôn Quant buổi tối](#47-luồng-ôn-quant-buổi-tối)
- [4.8 Luồng thêm bài xác suất mới](#48-luồng-thêm-bài-xác-suất-mới)
- [4.9 Luồng học một alpha từ thư viện](#49-luồng-học-một-alpha-từ-thư-viện)
- [4.10 Luồng đồng bộ giữa các thiết bị](#410-luồng-đồng-bộ-giữa-các-thiết-bị)
- [4.11 Luồng buổi học tối dẫn đường](#411-luồng-buổi-học-tối-dẫn-đường)
- [4.12 Luồng duyệt nội dung nháp](#412-luồng-duyệt-nội-dung-nháp)
- [4.13 Luồng theo dõi sức khỏe](#413-luồng-theo-dõi-sức-khỏe)
- [4.14 Luồng đào sâu một chủ đề](#414-luồng-đào-sâu-một-chủ-đề)
- [4.15 Đường ống tri thức](#415-đường-ống-tri-thức)

---

## 4.1 Luồng dữ liệu hằng ngày

```mermaid
flowchart LR
  cron[Actions cron 07:07 VN\nhoặc workflow_dispatch] --> fetch[Adapters lấy từng nguồn]
  fetch --> norm[Chuẩn hóa thành Item]
  norm --> dedupe[Khử trùng lặp]
  dedupe --> link[Gắn bài học / thuật ngữ liên quan]
  link --> rank[Xếp hạng theo sở thích]
  rank --> agent{AGENT_PROVIDER\nkhác none?}
  agent -- có --> edit[Viết 'Sáng nay có gì'\n'Vì sao đáng đọc']
  agent -- không --> json
  edit --> json[Ghi data/YYYY-MM-DD.json\n+ kiểm tra JSON Schema]
  json --> idx[Cập nhật data/index.json]
  idx --> commit[Commit dữ liệu]
  commit --> build[Build Astro + Pagefind]
  build --> deploy[Deploy GitHub Pages]
  deploy --> notify[Telegram, tùy chọn]
```

| Bước | Làm gì | File |
| --- | --- | --- |
| cron | Kích hoạt lúc `7 0 * * *`, `37 0 * * *`, `17 2 * * *` UTC (07:07, 07:37, 09:17 giờ VN); job `gate` (`crawler/should_run.py`) bỏ qua lượt theo lịch nếu đã có dữ liệu hôm nay (lịch GitHub có thể trễ hoặc bị bỏ; giao diện hiện "cập nhật mỗi ngày lúc 7h sáng" từ `site/src/lib/update-schedule.ts`, có test khớp với dòng cron). `workflow_dispatch` chạy tay lại **lần của hôm nay** (ghi đè file ngày). Không backfill được ngày cũ: các nguồn chỉ trả "24 giờ qua / 7 ngày qua" tính từ lúc gọi | [`.github/workflows/daily.yml`](../.github/workflows/daily.yml) |
| fetch | Mỗi adapter gọi nguồn, trả danh sách `Item`; lỗi một nguồn không dừng các nguồn khác. Đã làm: Hacker News, GitHub | [`crawler/adapters/`](../crawler/adapters/), [`crawler/runner.py`](../crawler/runner.py), [`crawler/http.py`](../crawler/http.py) |
| norm | Mỗi adapter đưa dữ liệu thô về `Item` (id = sha1 URL chuẩn hóa, tóm tắt ≤ 2 câu) bằng các hàm dùng chung | [`crawler/util.py`](../crawler/util.py), [`crawler/models.py`](../crawler/models.py) |
| dedupe | Gộp theo URL đã chuẩn hóa; bài HN trỏ tới repo GitHub gộp làm một (giữ item GitHub, ghi `also_on`). *Tiêu đề gần giống: Giai đoạn 2* | [`crawler/pipeline/dedupe.py`](../crawler/pipeline/dedupe.py) |
| link | Item có tag cụ thể (bỏ thẻ quá chung như `llm`) hoặc tiêu đề trùng bài học/thuật ngữ thì gắn `related_lessons`, `related_terms` | [`crawler/pipeline/link.py`](../crawler/pipeline/link.py) |
| rank | Giai đoạn 1: điểm log-chuẩn hóa theo chỉ số chính của nguồn, tối đa 15 item/mục. *Độ mới + từ khóa sở thích: Giai đoạn 2.* "Sao tăng nhanh": so sao với file ngày gần nhất trước đó | [`crawler/pipeline/rank.py`](../crawler/pipeline/rank.py), [`crawler/runner.py`](../crawler/runner.py) |
| agent | Chỉ chạy khi `AGENT_PROVIDER` khác `none` (local, Ollama); output phải qua schema và chốt chặn, sai thì bỏ qua; chạy lại cùng ngày giữ phần agent cũ | [`crawler/agent/`](../crawler/agent/), [agent.md](agent.md) |
| json | Validate với JSON Schema **trước** khi ghi; sai schema thì không ghi gì và thoát mã 2; ghi nguyên tử (file tạm rồi đổi tên) | [`schema/`](../schema/), [`crawler/storage.py`](../crawler/storage.py) |
| commit | Bot commit `data/` lên default branch (có rebase nếu nhánh vừa đổi) | `daily.yml` job `crawl` |
| archive | Ngày cũ hơn 90 ngày gộp vào `archive/YYYY-MM.json` trước khi commit | [`crawler/archive.py`](../crawler/archive.py) |
| build/deploy | Astro đọc `data/` và `archive/`, Pagefind lập chỉ mục, deploy bằng `actions/deploy-pages` | [`site/`](../site/), `daily.yml` job `build`, `deploy` |
| notify | Job `notify` gửi tin Telegram 1 lần/ngày khi có secret; lỗi chỉ ghi log, luôn thoát mã 0 | [`crawler/notify/telegram.py`](../crawler/notify/telegram.py) |

---

## 4.2 Sequence diagram của `daily.yml`

```mermaid
sequenceDiagram
  autonumber
  participant A as GitHub Actions
  participant AD as Adapters
  participant EXT as Nguồn ngoài
  participant P as Processor
  participant AG as Agent (tùy chọn)
  participant ST as Storage (data/)
  participant B as Build (Astro + Pagefind)
  participant D as GitHub Pages
  participant N as Telegram (tùy chọn)

  A->>AD: chạy crawl(date)
  par mỗi nguồn song song có giới hạn
    AD->>EXT: GET (retry + backoff)
    alt thành công
      EXT-->>AD: dữ liệu
    else lỗi sau retry
      AD-->>A: ghi log, đánh dấu nguồn lỗi
    end
  end
  AD->>P: danh sách thô
  alt không còn item nào và mọi nguồn lỗi
    P-->>A: exit 1 (workflow fail, GitHub gửi email)
  else có dữ liệu
    P->>P: normalize, dedupe, link, rank
    opt AGENT_PROVIDER khác none
      P->>AG: top item + danh sách bài học
      alt output hợp lệ theo schema
        AG-->>P: headline + why_read
      else lỗi hoặc sai schema
        AG-->>P: bỏ qua, dùng tóm tắt mặc định
      end
    end
    P->>ST: validate schema, ghi data/YYYY-MM-DD.json + index.json
    ST->>A: commit và push
    A->>B: build site
    alt build lỗi
      B-->>A: fail, bản deploy cũ vẫn chạy
    else build OK
      B->>D: deploy
      D-->>A: URL
      opt có token Telegram
        A->>N: sendMessage (bài học hôm nay + 3 tin)
        N-->>A: ok hoặc lỗi chỉ ghi log
      end
    end
  end
```

Lưu ý: commit bằng `GITHUB_TOKEN` **không** kích hoạt workflow khác, nên build và deploy là các job *cùng* `daily.yml`
(`needs:`), không phải workflow tách theo `push`.

---

## 4.3 Luồng người dùng buổi sáng

```mermaid
flowchart TD
  start{Mở từ đâu?} -->|Tin Telegram 06:15| link[Link trong tin nhắn]
  start -->|Icon màn hình chính| pwa[PWA, có thể offline]
  link --> today
  pwa --> today[/today - Hôm nay\n3 dòng Sáng nay có gì]
  today --> lesson[Đọc bài học hôm nay\n8-12 phút]
  lesson --> quiz[Làm quiz 3 câu]
  quiz --> news[Lướt tin: dev, AI, repo, paper]
  news --> act{Với mỗi item}
  act -->|s| save[Lưu vào /saved]
  act -->|mở| open[Mở bài gốc, đánh dấu đã đọc]
  act -->|bỏ qua| skip[Đã xem]
  save --> done
  open --> done
  skip --> done[Xong, streak +1 nếu đã học và làm quiz]
  today -.->|có thẻ ôn tới hạn| review[/review/]
```

| Bước | Chi tiết | File (dự kiến) |
| --- | --- | --- |
| Mở | Link ngắn cố định; PWA có icon và cache trang Hôm nay + bài học của ngày | `site/public/manifest.webmanifest`, `site/src/sw.ts` |
| Hôm nay | Tổng hợp từ `data/YYYY-MM-DD.json` mới nhất | `site/src/pages/today.astro` |
| Bài học | Bài của ngày theo lịch xoay track; nhãn "Bản nháp" nếu `status: draft` | `site/src/pages/lesson/[...slug].astro` |
| Quiz | Chấm ngay, giải thích; câu sai vào hàng ôn tập | `site/src/lib/quiz.ts` |
| Lưu/đã đọc | Ghi localStorage; phím tắt `j`/`k`/`o`/`s`/`/`/`?` trên máy tính | `site/src/lib/state.ts`, `site/src/lib/shortcuts.ts` |

---

## 4.4 Luồng học và ôn tập

```mermaid
flowchart LR
  L[Bài học] --> Q[Quiz 3 câu]
  Q --> R{Trả lời}
  R -- đúng --> OK[Ghi nhận đúng]
  R -- sai --> NEW[Tạo thẻ ôn tập]
  NEW --> QUEUE[Hàng ôn tập SM-2]
  QUEUE --> DUE{Đến ngày ôn?}
  DUE -- chưa --> QUEUE
  DUE -- rồi --> REV[Trang /review]
  REV --> GRADE[Chấm 0-5]
  GRADE --> SM2[SM-2 tính\nlần ôn kế tiếp]
  SM2 --> QUEUE
  OK --> STREAK
  REV --> STREAK[Streak: số ngày liên tiếp\nhoàn thành bài + quiz]
```

Trạng thái của một thẻ flashcard:

```mermaid
stateDiagram-v2
  [*] --> Moi: trả lời sai trong quiz\nhoặc thêm từ glossary
  Moi --> DangHoc: lần ôn đầu tiên
  DangHoc --> DangHoc: chấm < 3\n(đặt lại interval = 1 ngày)
  DangHoc --> OnTap: chấm >= 3 hai lần liên tiếp
  OnTap --> OnTap: chấm >= 3\n(interval x EF)
  OnTap --> DangHoc: chấm < 3 (quên)
  OnTap --> Thuoc: interval >= 21 ngày
  Thuoc --> OnTap: chấm < 3 (quên)
  Thuoc --> [*]: người dùng xóa thẻ
```

Quy tắc SM-2 dùng trong dự án (đơn giản hóa, kiểm thử bằng bảng ví dụ trong `tests/`): mỗi thẻ có `ease` (khởi tạo 2.5, tối thiểu 1.3),
`interval` (ngày) và `due` (ngày). Chấm `q` từ 0 đến 5: nếu `q < 3` thì `interval = 1` và lặp lại; nếu `q >= 3` thì
`interval` lần lượt là 1, 6, rồi `interval × ease`; `ease` cập nhật `ease + 0.1 − (5−q)(0.08 + (5−q)·0.02)`.

| Bước | File (dự kiến) |
| --- | --- |
| SM-2 và trạng thái thẻ | `site/src/lib/sm2.ts` + `tests/js/sm2.test.ts` |
| Streak | `site/src/lib/streak.ts` |
| Lưu trạng thái, export/import | `site/src/lib/state.ts` |

---

## 4.5 Luồng lỗi

```mermaid
flowchart TD
  S[Chạy crawl] --> F[Gọi một nguồn]
  F --> OK{OK?}
  OK -- có --> NEXT[Nguồn kế tiếp]
  OK -- 429/5xx/timeout --> RT{Còn lượt retry?}
  RT -- còn --> BO[Chờ backoff có jitter\ntôn trọng Retry-After] --> F
  RT -- hết --> SKIP[Bỏ nguồn này, ghi log\nđánh dấu failed trong data]
  OK -- 4xx khác/404 --> SKIP
  SKIP --> NEXT
  NEXT --> ALL{Tất cả nguồn lỗi?}
  ALL -- có --> FAIL[Workflow exit 1\nGitHub gửi email\nTrang giữ bản cũ]
  ALL -- không --> PROC[Xử lý và xếp hạng]
  PROC --> AG{Agent bật?}
  AG -- không --> W
  AG -- có --> AGOK{Output hợp lệ?}
  AGOK -- có --> W[Ghi và validate schema]
  AGOK -- không --> DEF[Dùng tóm tắt mặc định] --> W
  W --> SCH{Schema hợp lệ?}
  SCH -- không --> FAIL
  SCH -- có --> BLD[Build site]
  BLD --> BOK{Build OK?}
  BOK -- không --> KEEP[Giữ bản deploy cũ\nworkflow fail]
  BOK -- có --> DEP[Deploy] --> NT[Telegram, lỗi chỉ log]
```

| Tình huống | Hành vi | Nơi kiểm tra |
| --- | --- | --- |
| Một nguồn lỗi | Retry tối đa 3 lần (tổng 4 lần gọi), backoff mũ có jitter, tôn trọng `Retry-After` (tối đa 60 giây); lỗi 4xx khác và lỗi chứng chỉ TLS không retry; hết thì bỏ qua; file ngày ghi `sources[x].status = "failed"` để `/status` hiển thị | [`tests/test_http.py`](../tests/test_http.py), [`tests/test_runner.py`](../tests/test_runner.py) |
| Agent lỗi/rác | Rơi về tóm tắt mặc định; vẫn ghi dữ liệu | [`tests/test_agent.py`](../tests/test_agent.py) |
| Tất cả nguồn lỗi | `exit 1`, không ghi file | [`tests/test_runner.py`](../tests/test_runner.py) |
| Sai schema | `exit 2`, không ghi file hỏng vào repo | [`tests/test_schema.py`](../tests/test_schema.py) |
| Build lỗi | Job deploy không chạy → Pages giữ bản cũ | `daily.yml` (`needs: build`) |
| Cron không chạy | Không tự phát hiện được; `/status` hiện "cập nhật lần cuối" | `site/src/pages/status.astro`, [runbook](runbook.md) |

---

## 4.6 Luồng thêm nội dung

Thêm một nguồn mới:

```mermaid
flowchart LR
  A[/add-source tên/] --> SC[source-scout kiểm tra\ntài liệu, giới hạn, điều khoản]
  SC --> DOC[Cập nhật docs/sources.md\nvà ngày kiểm tra]
  DOC --> OK{Còn miễn phí\nvà cho phép tự động?}
  OK -- không --> STOP[Báo bạn và bỏ,\nghi vào mục Nguồn bị bỏ]
  OK -- có --> TPL[Tạo adapter từ template]
  TPL --> FX[Lưu fixture\ntests/fixtures/tên.*]
  FX --> TEST[Viết test không gọi mạng]
  TEST --> REG[Đăng ký trong\nconfig/sources.yaml]
  REG --> CR[code-reviewer]
```

Thêm một bài học:

```mermaid
flowchart LR
  B[/add-lesson track chủ đề/] --> W[lesson-writer\nviết nháp status: draft\nnguồn chính thức bắt buộc]
  W --> RV[lesson-reviewer\nđối chiếu từng khẳng định với nguồn]
  RV --> LIST{Có lỗi,\nthiếu, lỗi thời?}
  LIST -- có --> FIX[Sửa nháp] --> RV
  LIST -- không --> ME[Bạn duyệt]
  ME -- chưa --> FIX
  ME -- đạt --> PUB[status: reviewed\nlast_verified = hôm nay\nbỏ nhãn Bản nháp]
```

| Bước | File (dự kiến) |
| --- | --- |
| Template adapter | [`crawler/adapters/hackernews.py`](../crawler/adapters/hackernews.py) (JSON), [`rss.py`](../crawler/adapters/rss.py) (feed) |
| Đăng ký nguồn | `config/sources.yaml` |
| Subagent / command | `.claude/agents/*.md`, `.claude/commands/*.md` |
| Kiểm tra front-matter bài học | [`crawler/lessons.py`](../crawler/lessons.py), [`verify_sources.py`](../crawler/verify_sources.py), [`run_lesson_code.py`](../crawler/run_lesson_code.py); lint chạy trong `ci.yml`, verify trong `link-check.yml` |

---

## 4.7 Luồng ôn Quant buổi tối

> Mục Quant: xem [quant.md](quant.md). Trạng thái từng bước: cột "File" cập nhật khi code xong (bước Q1-Q8).

```mermaid
flowchart TD
  A[Mở /quant] --> B[Xem việc tối nay
theo tuần mẫu trong plan.yaml]
  B --> C{Hôm nay là ngày gì?}
  C -->|T2, T4: xác suất, thống kê| P[Làm bài xác suất có đồng hồ]
  C -->|T3, T5, T7: alpha trên BRAIN| J[Làm trên BRAIN, nhập tay]
  C -->|T6: tài chính định lượng| L[Đọc bài học quant]
  C -->|CN: ôn tuần| R[Ôn hàng SM-2 và đọc nhật ký alpha]
  P --> S[Bấm hiện gợi ý, rồi lời giải]
  S --> M[Xem mô phỏng: code và kết quả CI]
  M --> G{Tự chấm}
  G -->|đúng| OK[Ghi nhận, tăng tiến độ so với mốc]
  G -->|sai| Q[Vào hàng ôn SM-2 riêng của quant]
  J --> N[Ghi nhật ký alpha sau buổi BRAIN]
  N --> W{Biến thể thứ 4
cùng ý tưởng?}
  W -->|có| X[Cảnh báo: dừng, đổi ý tưởng]
  W -->|không| T
  OK --> T[Tick checklist tháng]
  Q --> T
  L --> T
  R --> T
  X --> T
  T --> E{Quá 7 ngày chưa xuất JSON?}
  E -->|có| Z[Nhắc xuất JSON]
```

| Bước | File |
| --- | --- |
| Việc tối nay, giai đoạn, mốc, đếm ngược | `quant/plan.yaml`, `crawler/quant.py`, `site/src/lib/quant-plan.ts` (đối chiếu bằng `tests/golden/quant_plan.json`), `site/src/pages/quant/index.astro` |
| Bài xác suất, đồng hồ, gợi ý, lời giải | `site/src/pages/quant/problem/index.astro`, `site/src/pages/quant/problem/[slug].astro`, `site/plugins/rehype-problem-sections.mjs`, `quant/problems/*.md` |
| Mô phỏng | `quant/problems/*_sim.py`, `quant/problems/_results.json`, `crawler/quant_sim.py` |
| SM-2 quant, tiến độ, checklist, sao lưu | `site/src/lib/quant-state.ts` (khóa `ai-daily:quant:v1`, tách khỏi `ai-daily:v1`) |
| Thi thử | `site/src/pages/quant/mock.astro`, `site/src/lib/quant-mock.ts`, mục `mock` của `quant/plan.yaml` |
| Nhật ký alpha | `site/src/pages/quant/journal.astro` (chỉ localStorage; xuất JSON/CSV) |
| Tin Telegram 19:30 | `.github/workflows/quant-evening.yml`, `crawler/notify/quant_evening.py` |
| Tin quant (arXiv q-fin, GitHub, blog) | `config/sources.yaml`, `crawler/adapters/arxiv.py` (`ArxivQuant`), `crawler/adapters/github.py` (`GitHubQuant`), mục "Quant" ở `site/src/components/Today.astro` |

---

## 4.8 Luồng thêm bài xác suất mới

```mermaid
flowchart LR
  A[/add-problem chủ đề độ khó/] --> W[quant-problem-writer:
viết đề MỚI và lời giải
status: draft]
  W --> S[Viết script mô phỏng
quant/problems/slug_sim.py]
  S --> V[make verify-problems:
ước lượng khớp đáp án
trong 4 sai số chuẩn?]
  V -->|lệch| F[Sửa đề, lời giải
hoặc script] --> V
  V -->|khớp| CI[CI chạy lại toàn bộ
và so với _results.json]
  CI --> RV[lesson-reviewer/quant review:
đối chiếu lời giải]
  RV --> ME[Bạn duyệt]
  ME -->|đạt| PUB[status: reviewed
bỏ nhãn Bản nháp]
  ME -->|chưa| F
```

| Bước | File |
| --- | --- |
| Định dạng bài, lint | `crawler/quant_problems.py` (`make quant-lint`) |
| Chạy và so mô phỏng | `crawler/quant_sim.py`, `make verify-problems` (`ARGS=--write` để ghi `_results.json`), bước "Mô phỏng Monte Carlo" trong `.github/workflows/ci.yml` |
| Subagent, lệnh | `.claude/agents/quant-problem-writer.md`, `.claude/agents/lesson-reviewer.md` (có phần bài xác suất), `.claude/commands/add-problem.md` |

---

## 4.9 Luồng học một alpha từ thư viện

```mermaid
flowchart TD
  A[/quant/alpha: chọn họ alpha/] --> D[Trang chi tiết:
tóm tắt ý tưởng kinh tế]
  D --> E[Đọc biểu thức đánh số
và bảng giải nghĩa toán tử]
  E --> F[Xem dấu vân tay:
turnover, Sharpe dữ liệu ngẫu nhiên
và dữ liệu có hiệu ứng, tương quan]
  F --> G{Khi nào hỏng?
Biến thể gợi ý tối đa 3}
  G --> H[Tự đối chiếu với BRAIN
ghi vào Ghi chú BRAIN
localStorage]
  H --> J[Ghi vào nhật ký alpha
ý tưởng và biểu thức điền sẵn]
  J --> K[Quy tắc 3 biến thể
ở nhật ký]
```

| Bước | File |
| --- | --- |
| Định nghĩa toán tử, bộ đánh giá an toàn | `crawler/alpha_ops.py`, `crawler/alpha_lab.py`, `quant/alphas/operators.yaml` |
| Alpha, lint, dấu vân tay | `quant/alphas/*.md`, `crawler/alphas.py`, `quant/alphas/_fingerprints.json` |
| Trang | `site/src/pages/quant/alpha/index.astro`, `site/src/pages/quant/alpha/[slug].astro` |
| Ghi chú BRAIN, điền sẵn nhật ký | `site/src/lib/quant-state.ts` (`alpha_notes`), `site/src/pages/quant/journal.astro` (`?idea=&expr=`) |

---

## 4.10 Luồng đồng bộ giữa các thiết bị

```mermaid
flowchart TD
  S[Cài đặt: nhập token Gist
và cụm mật khẩu] --> P{Đã có Gist?}
  P -->|chưa| C[Tạo Gist bí mật
chứa bản mã hóa]
  P -->|rồi| G[Tải Gist về]
  G --> D[Giải mã trong trình duyệt
sai mật khẩu thì dừng]
  D --> M[Gộp theo hợp:
thẻ ôn, nhật ký, điểm thi thử...]
  M --> L[Ghi vào localStorage]
  L --> U[Mã hóa bản đã gộp
và PATCH lên Gist]
  C --> L
```

| Bước | File |
| --- | --- |
| Mã hóa, giải mã | `site/src/lib/sync-crypto.ts` |
| Gộp, gọi API Gist | `site/src/lib/sync.ts` |
| Giao diện | `site/src/pages/settings.astro` |

## 4.11 Luồng buổi học tối dẫn đường

```mermaid
flowchart LR
  A[Quant: Bắt đầu buổi học] --> B[Danh sách bước theo thứ
trong tuần mẫu]
  B --> C[Bước tự nhận biết xong:
bài đến hạn, bài của ngày,
nhật ký, sao lưu]
  B --> D[Bước tick tay:
đọc bài, phiên BRAIN]
  C --> E[Tổng kết: bước xong,
số phút, đúng/sai hôm nay]
  D --> E
```

| Bước | File |
| --- | --- |
| Dựng bước (thuần hàm) | `site/src/lib/quant-session.ts` |
| Trang | `site/src/pages/quant/session.astro` |

## 4.12 Luồng duyệt nội dung nháp

```mermaid
flowchart TD
  A[/duyet: danh sách bài nháp/] --> B[Đọc bài, tick từng tiêu chí
lưu localStorage]
  B --> C{Đủ tiêu chí?}
  C -->|chưa| A
  C -->|rồi| D[Sao chép lệnh
make approve ARGS=...]
  D --> E[Bạn tự chạy lệnh trong terminal]
  E --> F[approve.py: draft thành reviewed
thêm last_verified, lint lại,
lỗi thì hoàn tác]
  F --> G[Bạn commit]
```

| Bước | File |
| --- | --- |
| Trang duyệt | `site/src/pages/duyet.astro`, `site/src/lib/review-checklist.ts` |
| Lệnh duyệt | `crawler/approve.py` (`make approve`) |

## 4.13 Luồng theo dõi sức khỏe

```mermaid
flowchart TD
  CR[Cron 07:07 VN] --> DATA[data/ngày.json]
  DATA --> SITE[Site]
  SITE --> ST{Dữ liệu cũ hơn 30 giờ?}
  ST -->|có| BAN[Thanh cảnh báo trên Hôm nay]
  DATA --> STK[Đếm ngày lỗi liên tiếp
của từng nguồn]
  STK --> STAT[/status/]
  STK --> TG[Tin Telegram: cảnh báo
nguồn lỗi từ 3 ngày]
  YOU[make health] --> GH[gh: lần chạy theo lịch,
secret] --> REP[Báo cáo]
  DATA --> REP
```

| Bước | File |
| --- | --- |
| Tuổi dữ liệu, thanh cảnh báo | `site/src/lib/update-schedule.ts`, `site/src/components/Today.astro` |
| Đếm ngày lỗi liên tiếp | `crawler/health.py`, `site/src/lib/health.ts` (đối chiếu bằng `tests/golden/failure_streaks.json`) |
| Kiểm tra chủ động | `make health` |

---

## 4.14 Luồng đào sâu một chủ đề

```mermaid
flowchart LR
  P[/dao-sau: chọn gói
hoặc Đào sâu paper hôm nay/] --> M[1 Bản đồ:
paper đã kiểm chứng,
bài học cần trước]
  M --> T[2 Hỏi gia sư:
5 bậc câu hỏi,
prompt sao chép]
  T --> C[3 Đọc mã:
file và dòng
ở commit cố định]
  C --> R[4 Tự cài lại:
script nhỏ chạy CPU,
so với lời giải mẫu]
  R --> W[5 Viết bài phân tích,
tự chấm rubric,
xuất .md]
  T -.-> J[Nhật ký: hiểu gì,
vướng gì,
gia sư AI sai ở đâu]
  C -.-> J
```

| Bước | File |
| --- | --- |
| Gói, lint, chạy lời giải mẫu | `deepdives/*.md`, `deepdives/*_solution.py`, `crawler/deepdives.py` (`make deepdive-lint`) |
| Prompt gia sư, trạng thái, xuất .md | `site/src/lib/deepdive.ts`, `site/src/lib/deep-state.ts` |
| Trang | `site/src/pages/dao-sau/index.astro`, `site/src/pages/dao-sau/[slug].astro`, `site/src/pages/dao-sau/tu-paper.astro` |

---

## 4.15 Đường ống tri thức

```mermaid
flowchart LR
  subgraph Actions[GitHub Actions, CPU, hằng ngày]
    C[Crawl] --> D[data/ngày.json]
    C --> A[abstracts/YYYY-MM.jsonl
abstract đầy đủ của paper đã chọn]
    D --> O[Số liệu vận hành ở /status]
  end
  subgraph Local[Máy chủ dự án, GPU 8 GB, hằng tuần]
    A --> X[Trích xuất bằng LLM qua Ollama
model, dataset, benchmark, kết quả]
    X --> G[Gộp thực thể, knowledge graph]
    G --> R[Báo cáo tuần có trích dẫn]
  end
  R -->|commit| D
  L[Trang gán nhãn trên site] -->|xuất JSON, commit| E[eval/labels/] --> M[Đo precision, recall, F1, nDCG
kèm bootstrap CI]
```

| Bước | File |
| --- | --- |
| Lưu abstract | `crawler/abstracts.py`, `crawler/__main__.py`, `crawler/adapters/arxiv.py`, `crawler/adapters/hf_papers.py`, bước commit trong `.github/workflows/daily.yml` |
| Số liệu vận hành | `site/src/lib/ops-metrics.ts`, `loadOpsRecords` trong `site/src/lib/data.ts`, `site/src/pages/status.astro` |
| Trích xuất, gộp, báo cáo, gán nhãn, đánh giá | chưa có (bước 2-4 của ADR-0010) |
