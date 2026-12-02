# Agent biên tập

> Mặc định **TẮT**. Bản tin và bài học hoạt động đầy đủ không cần agent. Code: [`crawler/agent/`](../crawler/agent/).
> Quyết định provider: [ADR-0002](decisions/ADR-0002-agent-provider.md).

## Mục lục

1. [Làm gì và không làm gì](#1-làm-gì-và-không-làm-gì)
2. [Bật agent chạy local bằng Ollama](#2-bật-agent-chạy-local-bằng-ollama)
3. [Luồng và chốt chặn](#3-luồng-và-chốt-chặn)
4. [Prompt](#4-prompt)
5. [Schema output](#5-schema-output)
6. [Chạy lại cùng ngày](#6-chạy-lại-cùng-ngày)
7. [Đánh giá bằng 20 mục bạn chấm tay](#7-đánh-giá-bằng-20-mục-bạn-chấm-tay)
8. [Giới hạn và rủi ro](#8-giới-hạn-và-rủi-ro)

## 1. Làm gì và không làm gì

Sau bước xếp hạng, agent nhận tối đa 12 mục nổi bật và viết:

| Trường | Nội dung | Hiển thị ở |
| --- | --- | --- |
| `headline` | đúng 3 dòng "Sáng nay có gì" | đầu trang Hôm nay, tin Telegram không dùng |
| `items[].why_read` | một câu "Vì sao đáng đọc" (≤ 200 ký tự) | thẻ tin |
| `items[].lessons`, `items[].terms` | slug bài học/thuật ngữ liên quan, **chỉ chọn trong danh mục có sẵn** | "Học thêm" |

Agent **không** tải bài gốc, không tóm tắt toàn văn, không thêm tin, không đổi xếp hạng. Nó chỉ nhìn tiêu đề, nguồn, mô tả ngắn, tag và số liệu mà crawler đã lấy được.

## 2. Bật agent chạy local bằng Ollama

GitHub Models (hướng ban đầu trong SPEC) đã ngừng, nên đường miễn phí và không cần thẻ là chạy **trên máy bạn**:

1. Cài [Ollama](https://ollama.com), rồi `ollama pull <model>`: chọn một model *instruct* cỡ 3B-8B (bản lượng tử mặc định vừa 8 GB VRAM). Tên model cụ thể do bạn chọn; kết quả phụ thuộc model nên hãy đo bằng [bộ đánh giá](#7-đánh-giá-bằng-20-mục-bạn-chấm-tay) trước khi tin.
2. Trong `.env` (xem [`.env.example`](../.env.example)):
   ```
   AGENT_PROVIDER=ollama
   OLLAMA_MODEL=<tên model đã pull>
   # OLLAMA_HOST=http://localhost:11434
   # AGENT_MAX_CALLS=2
   ```
3. `make crawl` rồi commit và push `data/` (Actions deploy lại site). Cron trên Actions chạy **không có agent** và không xóa phần agent của cùng ngày ([mục 6](#6-chạy-lại-cùng-ngày)).

Đã kiểm với tài liệu API chính thức của Ollama (xem [sources.md](sources.md)): `POST /api/generate` với `format` là JSON schema, `stream: false`; kết quả ở trường `response`. Provider gửi chính [`schema/agent_output.json`](../schema/agent_output.json) làm `format` (giải mã ràng buộc, xem bài *Đầu ra có cấu trúc*) và lùi về `format: "json"` nếu Ollama từ chối schema.

> **Chưa kiểm chứng với mô hình thật:** máy phát triển không có Ollama nên code được kiểm thử bằng provider giả và transport giả (xem [`tests/test_agent.py`](../tests/test_agent.py)). Hãy chạy `make agent-eval` với model của bạn để biết chất lượng thật.

## 2b. Provider

| `AGENT_PROVIDER` | Hành vi |
| --- | --- |
| `none` (mặc định) | không gọi gì |
| `ollama` | gọi Ollama local; cần `OLLAMA_MODEL` |
| giá trị khác | cấu hình lỗi: ghi cảnh báo và chạy như `none` (không fail) |

Thêm provider mới: cài lớp con của `Provider` trong [`providers.py`](../crawler/agent/providers.py), kiểm tra điều khoản và giới hạn miễn phí bằng subagent `source-scout`, ghi ADR.

## 3. Luồng và chốt chặn

```mermaid
flowchart TD
  R[Mục đã xếp hạng] --> S[Chọn tối đa 12 mục\nđiểm cao nhất]
  S --> P[Dựng prompt editor_v1:\nmục + danh mục bài học/thuật ngữ]
  P --> C{Gọi mô hình\n≤ AGENT_MAX_CALLS lần}
  C -->|lỗi mạng/mô hình| C
  C -->|có văn bản| J[Tách JSON]
  J -->|không có JSON hoặc\nsai schema| C
  J --> G[Chốt chặn từng phần]
  G --> A[Áp dụng phần hợp lệ]
  C -->|hết lượt| D[Dùng tóm tắt mặc định]
  G -->|không còn gì hợp lệ| D
```

Chốt chặn (đều có test trong [`tests/test_agent.py`](../tests/test_agent.py)):

| Chốt chặn | Xử lý khi vi phạm |
| --- | --- |
| Output không phải JSON hoặc sai [schema](../schema/agent_output.json) (sai số dòng headline, thừa trường, id sai dạng, dòng quá dài) | **bỏ cả output**, thử lại nếu còn lượt, hết lượt thì dùng mặc định |
| `id` không có trong danh sách đã đưa cho agent | loại mục đó |
| slug bài học/thuật ngữ không có trong repo | loại slug đó |
| Con số trong `why_read` không xuất hiện trong dữ liệu của chính mục đó (tiêu đề, mô tả, số liệu, tag) | loại `why_read` đó |
| Con số trong `headline` không xuất hiện trong dữ liệu đã đưa cho agent | loại cả `headline` |
| Có URL trong output | loại phần đó |
| Số lần gọi vượt `AGENT_MAX_CALLS` (mặc định 2) | dừng, dùng mặc định |
| Mọi ngoại lệ khi gọi mô hình | ghi log, không làm hỏng lần chạy |

Chốt chặn "số" chặn được kiểu bịa số liệu phổ biến nhưng **không** chặn bịa không dùng số (ví dụ gán sai ý nghĩa). Vì vậy vẫn cần [đánh giá của người](#7-đánh-giá-bằng-20-mục-bạn-chấm-tay).

## 4. Prompt

Nằm trong [`crawler/agent/prompts/editor_v1.md`](../crawler/agent/prompts/editor_v1.md); tên file chính là **phiên bản** (`PROMPT_VERSION = "editor_v1"`), được ghi vào `run.agent.prompt_version` của mỗi file ngày. Đổi prompt = tạo file mới (`editor_v2.md`), đổi hằng số, rồi chạy lại bộ đánh giá. Các quy tắc cứng trong prompt: chỉ dùng dữ liệu đã đưa, không bịa số liệu, không URL, tiếng Việt ngắn gọn, chỉ trả JSON.

## 5. Schema output

[`schema/agent_output.json`](../schema/agent_output.json):

```json
{
  "headline": ["dòng 1", "dòng 2", "dòng 3"],
  "items": [
    {"id": "a1b2c3d4e5f6", "why_read": "Một câu.", "lessons": ["inference-optimization/speculative-decoding"], "terms": ["kv-cache"]}
  ]
}
```

Phần này nằm trong file ngày dưới dạng `headline`, `items[].why_read` và thông tin chạy `run.agent` (`provider`, `model`, `prompt_version`, `calls`).

## 6. Chạy lại cùng ngày

Cron trên Actions (không có agent) và `make crawl` local (có agent) cùng ghi `data/<ngày>.json`. Để cron không xóa phần agent, [`carry_over`](../crawler/agent/editor.py) chép `headline`, `why_read` và `run.agent` từ file cùng ngày đã có sang bản mới (khớp theo `id` mục) khi bản mới không có agent. Nếu bản mới cũng có agent thì dùng bản mới.

## 7. Đánh giá bằng 20 mục bạn chấm tay

Bộ 20 mục cố định nằm ở [`agent_eval/items.json`](../agent_eval/items.json) (lấy từ dữ liệu mẫu, đủ bốn loại mục).

```bash
make agent-eval         # gọi agent đang cấu hình, ghi agent_eval/outputs/<model>.json và tạo file nhãn
# mở agent_eval/labels/<model>.json, với mỗi mục điền true/false cho:
#   dung_y (đúng ý), khong_bia (không bịa), co_ich (có ích)
make agent-eval-score   # in tỉ lệ đạt = số mục cả ba nhãn true / số mục đã chấm
```

Script cũng in độ phủ (bao nhiêu mục có `why_read`) và số phần bị chốt chặn loại. **Chạy lại mỗi khi đổi prompt hoặc model**, và giữ file nhãn trong git để so sánh các lần.

Mục tiêu đề xuất (bạn quyết định): chỉ bật agent trong dữ liệu thật khi tỉ lệ đạt đủ cao với model bạn chọn, đặc biệt nhãn `khong_bia`.

## 8. Giới hạn và rủi ro

- **Chưa có số đo chất lượng thật** cho tới khi bạn chạy [bộ đánh giá](#7-đánh-giá-bằng-20-mục-bạn-chấm-tay) với model của mình.
- Model nhỏ cục bộ dễ viết chung chung hoặc sai ý; luôn xem `why_read` như gợi ý, không phải sự thật.
- `why_read` chỉ có ở những ngày bạn chạy agent local; giao diện đã được thiết kế để đẹp khi thiếu dòng này.
- Prompt injection: tiêu đề/mô tả đến từ web bên ngoài và nằm trong prompt. Agent không có công cụ và không có quyền ghi, đầu ra bị ràng buộc bởi schema và chốt chặn, nên rủi ro thấp; tuy nhiên đừng mở rộng agent với công cụ mà không xem lại bài *Prompt injection và bảo mật agent*.
