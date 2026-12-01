---
title: "Đầu ra có cấu trúc: giải mã bị ràng buộc bằng ôtômát và ngữ pháp"
track: llm-engineering
order: 4
level: advanced
prerequisites: []
est_minutes: 9
tags: [structured-output, constrained-decoding, json, grammar, outlines, xgrammar]
sources:
  - title: "vLLM: Structured Outputs"
    url: "https://docs.vllm.ai/en/latest/features/structured_outputs.html"
    kind: official
    note: "Cách bật JSON schema, regex, grammar khi phục vụ mô hình; kiểm tra tên tham số theo phiên bản."
  - title: "XGrammar (kho mã chính thức)"
    url: "https://github.com/mlc-ai/xgrammar"
    kind: official
  - title: "Grammar-as-a-Drafter: More Tokens per Speculative Decoding Step on Grammar-Constrained Structured Outputs"
    url: "https://arxiv.org/abs/2611.28349"
    kind: paper
    published: 2026-11-20
    note: "Preprint mới, chưa bình duyệt. Theo abstract: dùng ngữ pháp như một bộ nháp thứ hai trong speculative decoding cho đầu ra có cấu trúc."
  - title: "XGrammar: Flexible and Efficient Structured Generation Engine for Large Language Models"
    url: "https://arxiv.org/abs/2411.15100"
    kind: paper
    published: 2024-11-22
  - title: "Efficient Guided Generation for Large Language Models"
    url: "https://arxiv.org/abs/2307.09702"
    kind: paper
    published: 2023-07-19
quiz:
  - q: "Giải mã bị ràng buộc (constrained decoding) bảo đảm điều gì mà việc chỉ nhờ prompt 'hãy trả JSON' không bảo đảm?"
    options:
      - "Nội dung JSON luôn đúng sự thật"
      - "Chuỗi sinh ra luôn khớp cấu trúc đã định (ví dụ regex, JSON schema, ngữ pháp)"
      - "Mô hình nhanh hơn gấp đôi"
      - "Mô hình không bao giờ lặp"
    answer: 1
    explain: "Tại mỗi bước, ôtômát/ngữ pháp che các token sẽ phá cấu trúc nên chỉ token hợp lệ mới có thể được chọn. Cấu trúc được bảo đảm, còn tính đúng của nội dung thì không."
  - q: "Cơ chế cốt lõi để che token là gì?"
    options:
      - "Cắt bớt từ vựng của mô hình vĩnh viễn"
      - "Tại mỗi bước, tính tập token hợp lệ từ trạng thái ôtômát/ngữ pháp và gán xác suất 0 (logit −∞) cho các token còn lại trước khi lấy mẫu"
      - "Huấn luyện lại mô hình với dữ liệu JSON"
      - "Chạy mô hình hai lần"
    answer: 1
    explain: "Outlines xây chỉ mục trên từ vựng ứng với các trạng thái của máy hữu hạn; XGrammar tối ưu việc thực thi ngữ pháp phi ngữ cảnh. Kết quả: mask token ở mỗi bước với chi phí nhỏ."
  - q: "Rủi ro nào vẫn còn khi dùng JSON schema ràng buộc?"
    options:
      - "JSON sẽ sai cú pháp"
      - "Giá trị có thể đúng cấu trúc nhưng sai nội dung hoặc bị cắt khi đạt giới hạn độ dài"
      - "Không thể dùng với tool calling"
      - "Mô hình không hiểu tiếng Việt"
    answer: 1
    explain: "Ràng buộc đảm bảo hình dạng, không đảm bảo ngữ nghĩa. Vẫn cần xác thực giá trị (khoảng, enum thực tế) và xử lý khi đầu ra bị cắt do max tokens."
status: draft
last_verified: null
---

## Vì sao cần biết

Phần mềm cần đầu ra mà chương trình phân tích được: JSON theo schema, lời gọi hàm, SQL, YAML. Nếu chỉ nhờ prompt, tỉ lệ vỡ định dạng nhỏ nhưng khác không; ở quy mô triệu lời gọi, đó là vô số lỗi phân tích và vòng thử lại tốn tiền. **[Giải mã bị ràng buộc](/glossary/constrained-decoding)** chuyển yêu cầu "hãy trả JSON" từ lời cầu xin thành bảo đảm của hệ thống.

## Trực giác

Viết thư theo biểu mẫu có sẵn ô: bạn chỉ được điền vào chỗ trống, không được viết ngoài khung. LLM vẫn "nghĩ" tự do, nhưng ở mỗi bước, các token làm hỏng biểu mẫu bị **che** (không thể được chọn). Biểu mẫu là ôtômát hoặc ngữ pháp; che là gán xác suất 0.

## Cơ chế chi tiết

**Hình thức hóa.** Cấu trúc cần sinh là một ngôn ngữ hình thức: regex (máy hữu hạn), JSON schema, hay ngữ pháp phi ngữ cảnh (CFG). Tại mỗi bước giải mã, từ trạng thái hiện tại tính **tập token hợp lệ**; token ngoài tập bị gán logit `−∞` trước softmax; rồi lấy mẫu như bình thường.

**Hiệu năng.** Tính tập hợp lệ trên toàn bộ từ vựng (hàng chục nghìn token) ở mỗi bước là đắt nếu làm ngây thơ. Hai hướng đáng biết:
- **Outlines** viết lại sinh văn bản thành chuyển trạng thái của máy hữu hạn và xây **chỉ mục trên từ vựng** nên tra tập token hợp lệ nhanh; hỗ trợ regex và CFG, độc lập mô hình, ít chi phí thêm theo paper.
- **XGrammar** thực thi ngữ pháp phi ngữ cảnh hiệu quả bằng cách chia từ vựng thành token *độc lập ngữ cảnh* (kiểm trước được) và token *phụ thuộc ngữ cảnh* (diễn giải khi chạy), nhờ vậy tăng tốc việc thực thi ngữ pháp.

**Kết hợp với [speculative decoding](/glossary/speculative-decoding).** Preprint trong Đọc thêm nhận xét: với đầu ra có cấu trúc, mô hình nháp không biết ràng buộc nên hay nháp sai các khóa/dấu phân cách trong khi bộ máy ngữ pháp đã biết chính xác token kế tiếp; họ dùng ngữ pháp như bộ nháp thứ hai.

```mermaid
flowchart LR
  P[Prompt + schema] --> L[LLM tính logits]
  S[Trạng thái ngữ pháp/ôtômát] --> M[Tập token hợp lệ]
  L --> K[Che: token không hợp lệ -> -∞]
  M --> K
  K --> Z[Lấy mẫu]
  Z --> U[Cập nhật trạng thái]
  U --> S
  Z --> O[Chuỗi đầu ra\nluôn khớp cấu trúc]
```

**Giới hạn.** Ràng buộc bảo đảm *hình dạng*, không bảo đảm *nội dung đúng*. Cũng cần chú ý: đầu ra có thể bị cắt giữa chừng khi hết `max_tokens` (JSON dở dang), và schema quá chặt có thể ép mô hình điền giá trị "cho đủ".

## Ví dụ chạy được

Thuần Python (CPU): một "mô hình ngôn ngữ" giả lập định viết `{"ok": true}` hoặc `{"ok": false}` nhưng 3% mỗi bước bị trượt sang token ngẫu nhiên. So bản không ràng buộc với bản có ôtômát che token:

```python
import json, random

random.seed(0)
VOCAB = ["{", "}", '"', "a", "b", ":", ",", " ", "true", "false", "ok", "x", "1", "[", "]"]
TARGETS = [
    ["{", '"', "ok", '"', ":", " ", "true", "}"],
    ["{", '"', "ok", '"', ":", " ", "false", "}"],
]


def random_logits():
    return {t: random.random() for t in VOCAB}


def fake_lm_logits(intended):
    """97% mỗi bước nghiêng mạnh về token định viết, 3% bị 'trượt' sang token ngẫu nhiên."""
    logits = random_logits()
    if intended is not None and random.random() < 0.97:
        logits[intended] += 5
    return logits


def allowed_next(prefix):
    """Ôtômát: các token tiếp theo sao cho prefix vẫn là tiền tố của một chuỗi đích."""
    n = len(prefix)
    return {t[n] for t in TARGETS if len(t) > n and t[:n] == prefix}


def sample(logits, mask=None):
    cand = [t for t in logits if mask is None or t in mask]
    return max(cand, key=lambda t: logits[t] + random.random() * 0.1)


def generate(constrained, max_len=8):
    plan = random.choice(TARGETS)
    out = []
    for step in range(max_len):
        mask = allowed_next(out) if constrained else None
        if constrained and not mask:
            break
        out.append(sample(fake_lm_logits(plan[step]), mask))
    return "".join(out)


def valid(s):
    try:
        obj = json.loads(s)
        return isinstance(obj, dict) and set(obj) == {"ok"} and isinstance(obj["ok"], bool)
    except ValueError:
        return False


N = 2000
for name, flag in (("không ràng buộc", False), ("có ôtômát che token", True)):
    ok = sum(valid(generate(flag)) for _ in range(N))
    print(f"{name:<22} hợp lệ {ok}/{N} = {ok / N:.1%}")
print("ví dụ có ràng buộc:", generate(True))
```

Kết quả khi chạy (2026-12-01):

```
không ràng buộc        hợp lệ 1563/2000 = 78.1%
có ôtômát che token    hợp lệ 2000/2000 = 100.0%
ví dụ có ràng buộc: {"ok": true}
```

Con số 78,1% do tôi đặt ra bằng mô hình giả lập (3% trượt mỗi bước, 8 bước), không phải tỉ lệ của một LLM thật; ý nghĩa là minh họa cơ chế: lỗi nhỏ mỗi bước tích lũy, còn che token loại bỏ lớp lỗi cấu trúc.

## Trong production

- **Dùng tính năng có sẵn** của máy chủ phục vụ (JSON schema, regex, grammar) thay vì tự viết; kiểm tra backend nào được hỗ trợ ở phiên bản của bạn.
- **Vẫn xác thực** sau khi sinh: kiểu, miền giá trị, quan hệ giữa các trường (ràng buộc không biết "ngày kết thúc phải sau ngày bắt đầu").
- **Cho phép lối thoát**: thêm trường như `"unknown": true` hoặc giá trị null để mô hình không bị ép bịa.
- **Đặt `max_tokens` đủ lớn** và xử lý trường hợp bị cắt (`finish_reason`).
- **Độ phức tạp schema**: schema khổng lồ làm tăng chi phí biên dịch ngữ pháp và độ trễ lần gọi đầu; cache.
- **Đo ảnh hưởng chất lượng**: ràng buộc có thể thay đổi phân phối đầu ra (đặc biệt khi ép quá chặt); chạy bộ đánh giá trước và sau.

## Lỗi hay gặp

1. **Nghĩ ràng buộc làm nội dung đúng**; nó chỉ làm cấu trúc đúng.
2. **Không xử lý đầu ra bị cắt**, parse JSON dở dang.
3. **Schema không có lựa chọn "không biết"**, ép bịa giá trị.
4. **Ràng buộc quá chi tiết** làm mô hình chệch khỏi nội dung tự nhiên.
5. **Dùng regex thủ công để "sửa" JSON** thay vì ràng buộc ngay lúc giải mã.

## Câu hỏi phỏng vấn thường gặp

1. **Giải mã bị ràng buộc hoạt động thế nào?** Gợi ý: trạng thái ôtômát/ngữ pháp, tập token hợp lệ, che logit, lấy mẫu; cập nhật trạng thái.
2. **Vì sao cần chỉ mục/tiền xử lý trên từ vựng?** Gợi ý: tránh duyệt cả từ vựng ở mỗi bước (Outlines, XGrammar).
3. **Hạn chế của structured output?** Gợi ý: không bảo đảm nội dung, có thể bị cắt, ép bịa nếu thiếu lối thoát, chi phí biên dịch schema.
