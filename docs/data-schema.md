# Schema dữ liệu

> Trạng thái: file ngày và `index.json` **đã hiện thực** (Giai đoạn 1). Model pydantic ở
> [`crawler/models.py`](../crawler/models.py) là nguồn sự thật; `make schema` sinh [`schema/`](../schema/) từ đó và test
> báo đỏ nếu hai bên lệch. Mục 5 (agent) có [`schema/agent_output.json`](../schema/agent_output.json) viết tay; mục 6 (bài học/thuật ngữ) được kiểm bởi [`crawler/lessons.py`](../crawler/lessons.py) (pydantic); mục 7 (localStorage) hiện thực ở [`site/src/lib/state.ts`](../site/src/lib/state.ts).

## Mục lục

1. [Tổng quan các file](#1-tổng-quan-các-file)
2. [`Item`](#2-item)
3. [File ngày `data/YYYY-MM-DD.json`](#3-file-ngày-datayyyy-mm-ddjson)
4. [`data/index.json`](#4-dataindexjson)
5. [Output của agent](#5-output-của-agent)
6. [Front-matter bài học và thuật ngữ](#6-front-matter-bài-học-và-thuật-ngữ)
7. [Trạng thái cá nhân (localStorage)](#7-trạng-thái-cá-nhân-localstorage)
8. [Quy tắc tương thích](#8-quy-tắc-tương-thích)

## 1. Tổng quan các file

| File | Ai ghi | Ai đọc | Schema |
| --- | --- | --- | --- |
| `data/YYYY-MM-DD.json` | crawler | site, crawler (tính sao tăng nhanh) | `schema/daily.schema.json` |
| `data/index.json` | crawler | site | `schema/index.schema.json` |
| `archive/YYYY-MM.json` | script gộp | site (trang lưu trữ) | `schema/archive.schema.json` |
| `lessons/<track>/<slug>.md` | lesson-writer + bạn | site, crawler (liên kết) | `schema/lesson-frontmatter.schema.json` |
| `glossary/<term>.md` | bạn / agent | site, crawler | `schema/term-frontmatter.schema.json` |
| agent output | agent | crawler | `schema/agent_output.json` |
| localStorage `ai-daily:v1` | trình duyệt | trình duyệt | `schema/client-state.schema.json` |

Mọi ngày dùng `YYYY-MM-DD` theo **giờ Việt Nam (UTC+7)**; mọi timestamp trong file là ISO 8601 **UTC** (`...Z`).

## 2. `Item`

| Trường | Kiểu | Bắt buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | string | có | Ổn định giữa các ngày: `sha1(url_chuẩn_hóa)[:12]`. Dùng làm khóa cho "đã đọc/đã lưu" |
| `title` | string | có | Giữ nguyên tiếng gốc (thường tiếng Anh) |
| `url` | string (URL) | có | Link bài gốc, đã chuẩn hóa (bỏ `utm_*`, fragment, `www.`, dấu `/` thừa) |
| `source` | enum | có | `hackernews`, `lobsters`, `devto`, `github`, `arxiv`, `hf_papers`, `arxiv_quant`, `github_quant`, `rss:<tên>` |
| `category` | enum | có | `dev_news`, `ai_news`, `repo`, `paper`, `quant` |
| `published_at` | datetime UTC | có | Thời điểm đăng; với repo là `created_at` |
| `score` | number | có | Điểm xếp hạng cuối (0–100), xem `docs/ranking.md` (Giai đoạn 2) |
| `metrics` | object | không | Số liệu thô của nguồn: `points`, `comments`, `stars`, `stars_delta`, `upvotes`... |
| `tags` | string[] | có | Chữ thường, tối đa 8; nguồn của tag: topic GitHub, tag dev.to/Lobsters, category arXiv |
| `summary` | string | có | Tối đa 2 câu, lấy từ mô tả/abstract có sẵn; không tải toàn văn |
| `why_read` | string | không | Chỉ có khi agent bật và output hợp lệ; một dòng |
| `related_lessons` | string[] | có (có thể rỗng) | slug bài học, dạng `<track>/<slug>` |
| `related_terms` | string[] | có (có thể rỗng) | slug thuật ngữ |
| `also_on` | string[] | không | Các nguồn khác cũng có item này sau khi khử trùng lặp (ví dụ HN trỏ tới repo) |

Ví dụ:

```json
{
  "id": "a1b2c3d4e5f6",
  "title": "Speculative decoding in vLLM",
  "url": "https://example.com/blog/spec-decoding",
  "source": "rss:huggingface",
  "category": "ai_news",
  "published_at": "2026-12-01T03:12:00Z",
  "score": 74.2,
  "metrics": {"points": 312, "comments": 88},
  "tags": ["inference", "llm", "speculative-decoding"],
  "summary": "Giải thích cách mô hình nháp đề xuất token để mô hình chính kiểm tra song song.",
  "related_lessons": ["inference/speculative-decoding"],
  "related_terms": ["speculative-decoding", "kv-cache"]
}
```

(Ví dụ minh họa; `example.com` không phải nguồn thật.)

## 3. File ngày `data/YYYY-MM-DD.json`

| Trường | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `schema_version` | int | Bắt đầu từ 1 |
| `date` | `YYYY-MM-DD` | Ngày (giờ VN) |
| `generated_at` | datetime UTC | Lúc crawler ghi file |
| `run` | object | `run_id`, `trigger` (`schedule` / `manual`), `duration_s`, `agent` (`{provider, model, prompt_version, calls}` hoặc `null`) |
| `sources` | object | Theo tên nguồn: `{status: "ok" \| "failed" \| "skipped", count, error?, fetched_at}`; nuôi trang `/status` |
| `headline` | string[] \| null | 3 dòng "Sáng nay có gì" từ agent; `null` nếu không có |
| `lesson_of_the_day` | string \| null | slug `<track>/<slug>` theo lịch xoay vòng; chọn bài `reviewed` trước, `draft` sau. **`null` cho tới Giai đoạn 3** (chưa có bài học) |
| `sections` | object | `dev_news`, `ai_news`, `repos`, `papers`, `quant`: mỗi mục là danh sách `Item` đã xếp hạng, tối đa 10–15 (mục `quant`: tối đa 5 mục mỗi nguồn, xem `max_per_source` trong `config/interests.yaml`). `quant` là trường **tùy chọn**: file ngày cũ không có vẫn hợp lệ (ADR-0006) |
| `rising_repos` | `Item[]` | Repo "tăng sao nhanh": so `stars` với file ngày trước; rỗng ở ngày đầu tiên |

Quy tắc kiểm tra thêm ngoài schema:

- Mọi `related_lessons` phải trỏ tới bài có thật trong `lessons/`.
- `id` không trùng nhau trong cùng một file.
- Không có `url` rỗng hoặc không phải `http(s)`.
- Nếu mọi `sources[*].status` là `failed` thì crawler không ghi file mà `exit 1`.

## 4. `data/index.json`

Danh sách các ngày có dữ liệu, để site dựng trang lưu trữ mà không phải quét thư mục.

```json
{
  "schema_version": 1,
  "latest": "2026-12-01",
  "days": [
    {"date": "2026-12-01", "items": 52, "sources_failed": [], "lesson": "inference/speculative-decoding"}
  ],
  "archived_months": ["2026-08"]
}
```

## 5. Output của agent

`schema/agent_output.json`. Agent chỉ được trả đúng cấu trúc này; mọi thứ khác bị loại.

| Trường | Kiểu | Ràng buộc |
| --- | --- | --- |
| `headline` | string[3] | đúng 3 dòng, mỗi dòng ≤ 160 ký tự |
| `items` | object[] | mỗi phần tử: `id` (phải có trong dữ liệu đầu vào), `why_read` (≤ 200 ký tự), `lessons` (slug có thật), `terms` (slug có thật) |

Guardrail: `id` lạ, slug không tồn tại hoặc trường thừa → loại phần tử đó (hoặc cả output nếu hỏng cấu trúc);
không bao giờ làm lần chạy fail. Chi tiết trong `docs/agent.md` (Giai đoạn 5).

## 6. Front-matter bài học và thuật ngữ

Bài học (`lessons/<track>/<slug>.md`):

| Trường | Kiểu | Ghi chú |
| --- | --- | --- |
| `title` | string | |
| `track` | enum | `ai-ml-foundations`, `llm-engineering`, `evaluation-stats`, `inference-optimization`, `mlops`, `devops-sre`, `linux-networking` |
| `level` | enum | `intermediate`, `advanced` (bỏ qua mức quá cơ bản theo yêu cầu) |
| `prerequisites` | string[] | slug bài tiên quyết; dựng sơ đồ lộ trình |
| `est_minutes` | int | 8–12 |
| `tags` | string[] | khớp với tag của `Item` để liên kết |
| `sources` | object[] | **bắt buộc, ≥ 1 nguồn `official`**: `{title, url, kind: official \| paper \| other, published?, note?}`; paper phải có `published` và xếp mới nhất trước |
| `quiz` | object[3] | `{q, options[], answer (index), explain}` |
| `status` | enum | `draft` / `reviewed` |
| `last_verified` | date | ngày `lesson-reviewer` và bạn xác nhận lần cuối |

CI từ chối bài thiếu `sources`, thiếu quiz, hoặc `status: reviewed` mà không có `last_verified`.

Thuật ngữ (`glossary/<slug>.md`): `term`, `aliases[]`, `definition` (1–2 câu), `tags[]`, `sources[]`, `related_lessons[]`.

## 7. Trạng thái cá nhân (localStorage)

Khóa `ai-daily:v1`, một đối tượng JSON; export/import chính là file này.

| Trường | Ý nghĩa |
| --- | --- |
| `version` | số nguyên, để migrate |
| `read` | `{itemId: ISO date}` đã đọc |
| `saved` | `{itemId: {saved_at, snapshot: {title, url, source}}}`, có snapshot vì dữ liệu ngày cũ có thể bị gộp vào archive |
| `cards` | `{cardId: {ease, interval, due, reps, state}}`, `state` ∈ `new, learning, review, mastered` |
| `quiz_log` | `{lessonSlug: {date, correct, total}}` |
| `streak` | `{current, best, last_day}` |
| `settings` | `{priority_tracks[], theme}` |

Không có dữ liệu định danh cá nhân. Giới hạn dung lượng localStorage (~5 MB) là đủ cho vài nghìn thẻ.

### Trạng thái Quant (localStorage, khóa `ai-daily:quant:v1`)

Tách hẳn khỏi `ai-daily:v1` để thẻ ôn tập quant không lẫn với flashcard AI/Ops. **Không bao giờ vào repo** (repo public); file export đặt trong `private/` (đã gitignore). Nguồn sự thật: [`site/src/lib/quant-state.ts`](../site/src/lib/quant-state.ts).

| Trường | Ý nghĩa |
| --- | --- |
| `version` | số nguyên |
| `problems` | `{slug: [{date, correct, seconds, mode: practice\|mock}]}` mọi lần làm bài |
| `cards` | `{"qp:<slug>": thẻ SM-2}`, cùng cấu trúc thẻ ở trên; bài sai vào đây, đến hạn ngày hôm sau |
| `mocks` | `[{id, date, score, total, seconds, answers[]}]` lịch sử thi thử |
| `journal` | nhật ký alpha: `{id, date, idea, expression, settings, data_category, sharpe, fitness, turnover, drawdown, max_corr, passed, why, next}` |
| `checklist` | `{"<YYYY-MM>\|<nội dung mục>": true}` mục checklist tháng đã tick |
| `last_export` | ISO, lần xuất JSON gần nhất (để nhắc sao lưu mỗi Chủ nhật, cảnh báo nếu quá 7 ngày) |

File export là `{app: "ai-daily-quant", exported_at, state}`; nhập nhầm file của phần AI/Ops (`app: "ai-daily"`) bị từ chối.

### `abstracts/YYYY-MM.jsonl` (ADR-0010)

Mỗi dòng là một paper đã vào bản tin (paper AI và arXiv q-fin): `{"id", "url", "title", "source", "date", "abstract"}`. `abstract` là toàn văn abstract lấy từ feed/API arXiv hoặc HF Daily Papers (điều khoản arXiv cho phép lưu metadata). Không trùng `id` trong cùng tháng. Dùng cho trích xuất tri thức chạy theo lô trên máy; site không đọc file này.

### `quant/problems/_results.json`

Sinh bởi `make verify-problems ARGS=--write`: `{z_max, problems: {slug: {n, estimate, se, z, answer, ok}}}`. CI chạy lại mô phỏng và so (đáp án đổi mà chưa cập nhật file này là lỗi).

## 8. Quy tắc tương thích

- Thêm trường tùy chọn: không đổi `schema_version`.
- Đổi tên/xóa/đổi nghĩa trường: tăng `schema_version`, thêm bước migrate trong site (đọc được cả bản cũ trong `archive/`), ghi vào CHANGELOG và một ADR.
- Site phải chịu được trường tùy chọn vắng mặt (đặc biệt `why_read`, `headline`).
