---
title: "LoRA và QLoRA: fine-tune mô hình lớn trên GPU nhỏ"
track: ai-ml-foundations
order: 5
level: intermediate
prerequisites: [ai-ml-foundations/training-memory-and-compute-budgeting]
est_minutes: 10
tags: [lora, qlora, peft, fine-tuning, quantization, adapters]
sources:
  - title: "Hugging Face PEFT documentation"
    url: "https://huggingface.co/docs/peft/index"
    kind: official
    note: "Thư viện triển khai LoRA và các phương pháp tinh chỉnh hiệu quả tham số; xem phần LoRA và quantization."
  - title: "Where You Backpropagate Matters: Token Hypothesis for Memory-Efficient Fine-Tuning"
    url: "https://arxiv.org/abs/2611.40111"
    kind: paper
    published: 2026-11-29
    note: "Preprint mới, chưa bình duyệt. Theo abstract: adapter hạng thấp giảm phần tham số nhưng không giảm activation, vốn tăng tuyến tính theo độ dài chuỗi."
  - title: "QLoRA: Efficient Finetuning of Quantized LLMs"
    url: "https://arxiv.org/abs/2305.14314"
    kind: paper
    published: 2023-05-23
  - title: "LoRA: Low-Rank Adaptation of Large Language Models"
    url: "https://arxiv.org/abs/2106.09685"
    kind: paper
    published: 2021-06-17
quiz:
  - q: "LoRA làm gì với trọng số mô hình gốc?"
    options:
      - "Cập nhật toàn bộ"
      - "Đóng băng chúng và chỉ huấn luyện hai ma trận hạng thấp B và A thêm vào, với ΔW = B·A"
      - "Xóa bớt một nửa"
      - "Lượng tử hóa xuống 2 bit"
    answer: 1
    explain: "Paper LoRA: đóng băng trọng số tiền huấn luyện và chèn các ma trận phân rã hạng thấp có thể huấn luyện vào mỗi lớp, giảm mạnh số tham số cần huấn luyện."
  - q: "Vì sao khởi tạo B bằng 0 (và A ngẫu nhiên nhỏ) trong LoRA?"
    options:
      - "Để mô hình chạy nhanh hơn"
      - "Để lúc bắt đầu ΔW = 0, mô hình khởi đầu giống hệt mô hình gốc"
      - "Để B không bao giờ được huấn luyện"
      - "Để tiết kiệm bộ nhớ"
    answer: 1
    explain: "Với B = 0, B·A = 0 nên đầu ra ban đầu bằng mô hình gốc; huấn luyện bắt đầu từ điểm đã tốt. Ví dụ trong bài kiểm chứng điều này."
  - q: "QLoRA đạt tiết kiệm bộ nhớ như thế nào?"
    options:
      - "Huấn luyện mọi trọng số ở 4 bit"
      - "Lan truyền ngược gradient qua mô hình gốc đóng băng ở 4 bit (NF4) vào các adapter LoRA, giữ adapter ở độ chính xác cao hơn"
      - "Bỏ optimizer"
      - "Dùng CPU thay GPU"
    answer: 1
    explain: "Theo abstract, QLoRA lan truyền gradient qua mô hình tiền huấn luyện đã đóng băng và lượng tử hóa 4 bit vào Low Rank Adapters, đủ để fine-tune mô hình 65B trên một GPU 48 GB."
status: draft
last_verified: null
---

## Vì sao cần biết

Fine-tune đầy đủ một mô hình 8B cần cỡ 128 GB cho trạng thái huấn luyện (bài trước), không khả thi trên GPU 8 GB. [LoRA](/glossary/lora) và [QLoRA](/glossary/qlora) cho phép thích nghi mô hình lớn với dữ liệu của bạn bằng cách chỉ huấn luyện một phần rất nhỏ tham số, trên phần cứng nhỏ. Đây là kỹ thuật fine-tune phổ biến nhất hiện nay và là nền cho nhiều câu hỏi phỏng vấn.

## Trực giác

Thay vì sơn lại cả tòa nhà, bạn dán một lớp giấy dán tường mỏng lên những bức tường quan trọng. Giả định của LoRA: **thay đổi cần thiết khi thích nghi mô hình nằm trong một không gian chiều thấp**, nên có thể biểu diễn bằng tích của hai ma trận nhỏ thay vì một ma trận khổng lồ.

## Cơ chế chi tiết

**LoRA.** Với ma trận trọng số `W` (d×k) đóng băng, học `ΔW = B·A` với `B` (d×r), `A` (r×k), `r` rất nhỏ. Đầu ra: `y = W x + (α/r)·B A x`. Khởi tạo `B = 0`, `A` ngẫu nhiên nhỏ nên `ΔW = 0` lúc đầu. Số tham số huấn luyện mỗi ma trận: `r(d+k)` thay vì `d·k`. Sau huấn luyện có thể **gộp** `W' = W + (α/r)·B A` để phục vụ không tốn thêm độ trễ, hoặc giữ adapter rời để đổi nhiều tác vụ trên một mô hình gốc.

**QLoRA.** Giữ mô hình gốc ở 4 bit (kiểu dữ liệu NormalFloat NF4) và đóng băng; gradient lan truyền ngược qua nó vào adapter LoRA. Theo abstract, đủ để fine-tune mô hình 65B trên một GPU 48 GB mà giữ chất lượng của fine-tune 16 bit đầy đủ; họ cũng giới thiệu quantization kép và paged optimizers.

**Điều LoRA không làm.** Bộ nhớ activation vẫn tăng tuyến tính theo độ dài chuỗi: preprint trong Đọc thêm nêu đúng điểm này (các phương pháp hiệu quả tham số giảm phía tham số nhưng không đụng tới activation), nên vẫn cần [gradient checkpointing](/glossary/gradient-checkpointing) và batch/độ dài hợp lý.

```mermaid
flowchart LR
  X[x] --> W[W đóng băng\n(4-bit nếu QLoRA)]
  X --> A[A: r×k]
  A --> B[B: d×r]
  W --> S((+))
  B -->|nhân α/r| S
  S --> Y[y]
```

**Siêu tham số quan trọng**: hạng `r` (thường vài chục trở xuống), `α` (hệ số co giãn), các ma trận đích (attention `q,k,v,o` và đôi khi MLP), tỉ lệ dropout, learning rate (thường cao hơn fine-tune đầy đủ). Mặc định cụ thể phụ thuộc phiên bản thư viện; xem tài liệu PEFT.

## Ví dụ chạy được

Kiểm chứng toán học của LoRA bằng numpy (CPU) và đếm tham số cho ma trận 4096×4096:

```python
import numpy as np

rng = np.random.default_rng(0)
d, k, r, alpha = 4096, 4096, 16, 32
full, lora = d * k, r * (d + k)
print(f"W: {full:,} tham số | LoRA r={r}: {lora:,} tham số = {lora / full:.2%}")

d_s, k_s, r_s = 64, 48, 4  # kiểm chứng trên ma trận nhỏ
W = rng.standard_normal((d_s, k_s))
A = rng.standard_normal((r_s, k_s)) * 0.01  # khởi tạo ngẫu nhiên
B = np.zeros((d_s, r_s))  # khởi tạo bằng 0: lúc đầu ΔW = 0
x = rng.standard_normal(k_s)
scale = alpha / r_s
y0 = W @ x
y_adapter = W @ x + scale * (B @ (A @ x))
print("lúc đầu đầu ra giống mô hình gốc:", bool(np.allclose(y0, y_adapter)))

B = rng.standard_normal((d_s, r_s)) * 0.1  # giả sử đã huấn luyện
y_adapter = W @ x + scale * (B @ (A @ x))
W_merged = W + scale * (B @ A)  # gộp adapter vào trọng số để phục vụ
print("gộp trọng số cho cùng kết quả:", bool(np.allclose(y_adapter, W_merged @ x)))
print("hạng của ΔW:", np.linalg.matrix_rank(scale * (B @ A)), "(<= r =", r_s, ")")
```

Kết quả khi chạy (2026-12-01):

```
W: 16,777,216 tham số | LoRA r=16: 131,072 tham số = 0.78%
lúc đầu đầu ra giống mô hình gốc: True
gộp trọng số cho cùng kết quả: True
hạng của ΔW: 4 (<= r = 4 )
```

Một ma trận 4096×4096 chỉ cần 0,78% số tham số khi dùng `r = 16`. Để chạy thật với thư viện PEFT và `bitsandbytes` (cần GPU và cài thêm thư viện), cấu hình tối thiểu gồm: nạp mô hình ở 4 bit, tạo `LoraConfig(r=..., lora_alpha=..., target_modules=[...])`, bọc bằng `get_peft_model`. Tra tên tham số theo phiên bản bạn dùng trong tài liệu PEFT.

## Trong production

- **Bắt đầu bằng chuẩn so sánh**: đo mô hình gốc với prompt tốt trước; fine-tune chỉ đáng khi cải thiện đo được (bài đánh giá).
- **Dữ liệu quan trọng hơn thuật toán**: 1.000 ví dụ sạch, đúng định dạng thường tốt hơn 50.000 ví dụ nhiễu.
- **Quản lý adapter**: lưu adapter nhỏ (vài chục MB) kèm phiên bản mô hình gốc và cấu hình; gộp khi cần phục vụ độ trễ thấp, hoặc nạp động nhiều adapter.
- **Quên thảm họa**: fine-tune làm mô hình giỏi tác vụ hẹp nhưng có thể kém ở nơi khác; đánh giá cả năng lực chung.
- **Bộ nhớ thật**: nhớ activation; dùng gradient checkpointing, batch nhỏ + tích lũy gradient.
- **Giấy phép** của mô hình gốc và dữ liệu.

## Lỗi hay gặp

1. **Đặt `r` quá lớn "cho chắc"** làm mất lợi thế bộ nhớ mà không nhất thiết tốt hơn.
2. **Chỉ gắn LoRA vào vài ma trận** rồi kết luận LoRA yếu; thử thêm các lớp khác.
3. **Quên khớp định dạng prompt** giữa lúc huấn luyện và suy luận.
4. **Gộp adapter vào mô hình đã lượng tử** mà không kiểm tra sai số.
5. **Đánh giá trên chính dữ liệu huấn luyện** (xem bài thiết kế bộ đánh giá).

## Câu hỏi phỏng vấn thường gặp

1. **LoRA hoạt động thế nào và vì sao tiết kiệm bộ nhớ?** Gợi ý: đóng băng W, học BA hạng thấp; chỉ gradient và optimizer cho adapter; 0,78% tham số ở r=16.
2. **QLoRA thêm gì so với LoRA?** Gợi ý: mô hình gốc 4-bit NF4 đóng băng, quantization kép, paged optimizers; gradient qua mô hình lượng tử vào adapter.
3. **Khi nào chọn [RAG](/glossary/rag), khi nào chọn fine-tune?** Gợi ý: RAG cho kiến thức thay đổi/trích nguồn; fine-tune cho hành vi/định dạng/phong cách; thường kết hợp.
