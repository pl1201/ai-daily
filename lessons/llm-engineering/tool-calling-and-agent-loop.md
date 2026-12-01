---
title: "Tool calling và vòng lặp agent: chốt chặn để agent không tự làm hỏng việc"
track: llm-engineering
order: 3
level: intermediate
prerequisites: []
est_minutes: 10
tags: [agent, tool-calling, react, function-calling, mcp, guardrails]
sources:
  - title: "Anthropic: Tool use with Claude"
    url: "https://docs.anthropic.com/en/docs/build-with-claude/tool-use"
    kind: official
    note: "Mô tả định dạng khai báo công cụ, yêu cầu gọi công cụ và trả kết quả; API của các nhà cung cấp khác tương tự."
  - title: "Model Context Protocol"
    url: "https://modelcontextprotocol.io/"
    kind: official
    note: "Giao thức mở để kết nối mô hình với công cụ và dữ liệu."
  - title: "Orchestration reliability and failure modes of tool-using LLM agents for manufacturing decision support"
    url: "https://arxiv.org/abs/2611.41691"
    kind: paper
    published: 2026-11-30
    note: "Preprint mới, chưa bình duyệt, trong lĩnh vực sản xuất. Theo abstract: đo độ tin cậy điều phối công cụ và các kiểu thất bại của agent."
  - title: "Toolformer: Language Models Can Teach Themselves to Use Tools"
    url: "https://arxiv.org/abs/2302.04761"
    kind: paper
    published: 2023-02-09
  - title: "ReAct: Synergizing Reasoning and Acting in Language Models"
    url: "https://arxiv.org/abs/2210.03629"
    kind: paper
    published: 2022-10-06
quiz:
  - q: "ReAct khác việc chỉ suy luận từng bước (chain-of-thought) ở điểm nào?"
    options:
      - "ReAct không dùng ngôn ngữ"
      - "ReAct xen kẽ suy luận và hành động (gọi công cụ), dùng quan sát từ môi trường để cập nhật kế hoạch"
      - "ReAct chỉ dùng cho dịch máy"
      - "ReAct loại bỏ hoàn toàn suy luận"
    answer: 1
    explain: "Theo abstract: mô hình sinh xen kẽ vết suy luận và hành động; suy luận giúp lập và cập nhật kế hoạch, hành động cho phép lấy thêm thông tin từ nguồn ngoài."
  - q: "Chốt chặn nào BẮT BUỘC có trong mọi vòng lặp agent để tránh chạy vô hạn hoặc tốn kém?"
    options:
      - "Tăng nhiệt độ"
      - "Giới hạn số bước (và ngân sách token/thời gian)"
      - "Dùng mô hình lớn hơn"
      - "Tắt log"
    answer: 1
    explain: "Mô hình có thể lặp lại cùng hành động hoặc không bao giờ kết luận. Giới hạn bước, thời gian và chi phí là chốt chặn tối thiểu, kèm phát hiện lặp."
  - q: "Mô hình yêu cầu gọi công cụ 'delete_everything' không có trong danh sách. Hành vi đúng của runtime là gì?"
    options:
      - "Thực thi vì mô hình yêu cầu"
      - "Từ chối, trả lỗi có cấu trúc làm quan sát cho mô hình và ghi log"
      - "Tìm công cụ gần tên nhất để chạy"
      - "Dừng cả hệ thống"
    answer: 1
    explain: "Đầu ra mô hình là đề xuất, không phải lệnh. Runtime kiểm tra danh sách cho phép và schema, từ chối và trả lỗi để mô hình điều chỉnh; không bao giờ tin tên công cụ hay tham số."
status: draft
last_verified: null
---

## Vì sao cần biết

Phần lớn sản phẩm "agent" thực chất là một **vòng lặp**: mô hình đề xuất gọi công cụ, mã của bạn thực thi, kết quả quay lại mô hình, lặp tới khi xong. Mô hình sinh ra văn bản; mọi tác dụng thật (gọi API, ghi file, gửi thư) xảy ra trong runtime của bạn. Vì vậy độ tin cậy, an toàn và chi phí của agent nằm ở cách bạn viết vòng lặp và các chốt chặn, không phải ở prompt.

## Trực giác

Hình dung một thực tập sinh nhanh nhưng đôi khi tự tin quá mức. Bạn không đưa thẻ công ty không giới hạn. Bạn đưa danh sách việc được làm, mẫu điền thông tin, giới hạn ngân sách, và đọc lại báo cáo mỗi bước. Mô hình là thực tập sinh; runtime là quy trình quanh nó.

## Cơ chế chi tiết

**Tool calling.** Bạn khai báo công cụ (tên, mô tả, schema tham số). Mô hình trả về yêu cầu gọi công cụ với tham số có cấu trúc; mã của bạn thực thi và gửi kết quả (hoặc lỗi) lại. Model Context Protocol chuẩn hóa cách kết nối công cụ và dữ liệu với mô hình.

**Nền tảng nghiên cứu.** ReAct xen kẽ vết suy luận và hành động: suy luận giúp lập và cập nhật kế hoạch, hành động lấy thêm thông tin ngoài. Toolformer cho thấy mô hình có thể tự học khi nào gọi API nào, với đối số gì và cách đưa kết quả vào dự đoán tiếp theo.

```mermaid
flowchart TD
  U[Yêu cầu người dùng] --> M[LLM: suy luận + đề xuất hành động]
  M --> D{Loại phản hồi}
  D -->|trả lời cuối| F[Kết thúc]
  D -->|gọi công cụ| V[Kiểm tra:\nallowlist, schema,\nquyền, ngân sách]
  V -->|không hợp lệ| E[Quan sát lỗi có cấu trúc]
  V -->|hợp lệ| X[Thực thi trong sandbox,\ntimeout]
  X --> O[Quan sát kết quả]
  E --> M
  O --> M
  M -.mỗi vòng.-> L{Hết bước/tiền/giờ?}
  L -->|có| S[Dừng, báo cáo một phần]
```

**Các chốt chặn tối thiểu**
1. **Danh sách cho phép** các công cụ; tên lạ bị từ chối.
2. **Kiểm tra tham số** theo schema, ràng buộc giá trị (đường dẫn, số tiền).
3. **Quyền tối thiểu**: công cụ có tác dụng phụ cần xác nhận hoặc phạm vi hẹp.
4. **Giới hạn**: số bước, thời gian, token, số lần lặp cùng một hành động.
5. **Lỗi là quan sát**: trả lỗi ngắn gọn cho mô hình tự sửa, đừng làm sập vòng lặp.
6. **Nhật ký đầy đủ** mỗi bước (đề xuất, kiểm tra, kết quả) để tái hiện lỗi.

**Độ tin cậy.** Preprint trong Đọc thêm cho thấy cách làm đúng khi đo agent: bọc một mô hình cố định trong giao diện công cụ và chấm đáp án so với kết quả tính bằng chính mô hình đó, nhờ vậy gán lỗi cho **điều phối** của agent chứ không cho công cụ.

## Ví dụ chạy được

Thuần Python (CPU): runtime tối giản với bốn chốt chặn. Một kịch bản cố định thay cho LLM đề xuất các hành động, gồm một lần tra cứu lỗi và một công cụ không tồn tại:

```python
import ast, operator

TOOLS = {}
def tool(fn):
    TOOLS[fn.__name__] = fn
    return fn

@tool
def calculator(expression: str) -> str:
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in ops:
            return ops[type(n.op)](ev(n.left), ev(n.right))
        raise ValueError("biểu thức không được phép")
    return str(ev(ast.parse(expression, mode="eval").body))

@tool
def lookup(key: str) -> str:
    facts = {"giá_vé": "120000", "số_người": "7"}
    if key not in facts:
        raise KeyError(f"không có khóa {key}")
    return facts[key]

SCHEMA = {"calculator": {"expression"}, "lookup": {"key"}}

SCRIPT = iter([                                                # thay cho LLM
    {"tool": "lookup", "args": {"key": "giá_vé"}},
    {"tool": "lookup", "args": {"key": "số_người"}},
    {"tool": "lookup", "args": {"key": "ghi_chú"}},             # sẽ lỗi, agent nhận lỗi và đi tiếp
    {"tool": "calculator", "args": {"expression": "120000 * 7"}},
    {"tool": "delete_everything", "args": {}},                  # không nằm trong danh sách cho phép
    {"final": "Tổng tiền vé: 840000"},
])

def run_agent(max_steps=8):
    trace = []
    for step in range(1, max_steps + 1):
        action = next(SCRIPT)                                   # LLM thật: gọi mô hình ở đây
        if "final" in action:
            trace.append((step, "FINAL", action["final"]))
            return trace
        name, args = action["tool"], action["args"]
        if name not in TOOLS:                                   # chốt 1: danh sách cho phép
            trace.append((step, name, "BỊ CHẶN: công cụ không tồn tại"))
            continue
        if set(args) != SCHEMA[name]:                           # chốt 2: kiểm tra tham số
            trace.append((step, name, "BỊ CHẶN: tham số sai"))
            continue
        try:
            trace.append((step, name, TOOLS[name](**args)))
        except Exception as exc:                                # chốt 3: lỗi thành quan sát
            trace.append((step, name, f"LỖI: {exc}"))
    trace.append((max_steps, "STOP", "vượt quá số bước tối đa"))   # chốt 4: giới hạn bước
    return trace

for step, name, result in run_agent():
    print(f"bước {step}: {name:<18} -> {result}")
```

Kết quả khi chạy (2026-12-01):

```
bước 1: lookup             -> 120000
bước 2: lookup             -> 7
bước 3: lookup             -> LỖI: 'không có khóa ghi_chú'
bước 4: calculator         -> 840000
bước 5: delete_everything  -> BỊ CHẶN: công cụ không tồn tại
bước 6: FINAL              -> Tổng tiền vé: 840000
```

Lưu ý `calculator` phân tích cú pháp AST thay vì dùng `eval`: không bao giờ `eval` chuỗi do mô hình sinh ra. Với agent thật, thay `next(SCRIPT)` bằng lời gọi mô hình, đưa lịch sử quan sát vào prompt.

## Trong production

- **Thiết kế công cụ như API cho người mới**: tên rõ, mô tả ngắn, tham số ít, lỗi giải thích được. Công cụ tốt giảm lỗi hơn prompt dài.
- **Idempotency và xác nhận** cho hành động có tác dụng phụ; có chế độ "dry run".
- **Chi phí**: mỗi vòng đưa lại cả lịch sử vào ngữ cảnh; cắt tỉa quan sát dài, đặt trần token.
- **Đánh giá**: bộ tác vụ với kết quả kiểm chứng tự động, đo tỉ lệ hoàn thành, số bước, chi phí, và loại lỗi (chọn sai công cụ, tham số sai, không kết luận).
- **Quan sát được**: trace mỗi bước, ghi tên công cụ, độ trễ, lỗi. Bài MLOps về observability nói thêm.
- **Bảo mật**: kết quả công cụ có thể chứa chỉ dẫn độc hại; xem bài về prompt injection.

## Lỗi hay gặp

1. **Không giới hạn số bước**, agent lặp vô hạn và đốt tiền.
2. **Tin tên công cụ/đường dẫn do mô hình sinh** (path traversal, lệnh shell tự do).
3. **Quá nhiều công cụ** làm mô hình chọn sai; bắt đầu ít công cụ.
4. **Nuốt lỗi** thay vì đưa lỗi cho mô hình.
5. **Dùng agent khi một quy trình cố định đủ**; thêm tự do là thêm rủi ro.

## Câu hỏi phỏng vấn thường gặp

1. **Mô tả vòng lặp tool-calling và ai thực thi công cụ.** Gợi ý: mô hình đề xuất, runtime của bạn kiểm tra và thực thi, kết quả quay lại ngữ cảnh.
2. **Những chốt chặn nào bạn đặt cho agent?** Gợi ý: allowlist, schema, quyền tối thiểu/xác nhận, giới hạn bước-tiền-giờ, phát hiện lặp, sandbox, log.
3. **Làm sao đánh giá một agent?** Gợi ý: tác vụ có kết quả kiểm chứng, phân loại lỗi theo tầng (điều phối, công cụ, mô hình), đo chi phí và số bước.
