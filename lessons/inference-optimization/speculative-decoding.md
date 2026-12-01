---
title: "Speculative decoding: nháp rẻ, kiểm chứng song song, giữ nguyên phân phối"
track: inference-optimization
order: 3
level: advanced
prerequisites: [inference-optimization/kv-cache-and-paged-attention]
est_minutes: 10
tags: [speculative-decoding, inference, latency, decoding, draft-model]
sources:
  - title: "vLLM documentation"
    url: "https://docs.vllm.ai/en/latest/"
    kind: official
    note: "Tìm mục speculative decoding để biết phương pháp và cờ được hỗ trợ ở phiên bản bạn dùng."
  - title: "Hugging Face Transformers: Generation strategies"
    url: "https://huggingface.co/docs/transformers/main/en/generation_strategies"
    kind: official
    note: "Có mục assisted generation (giải mã với mô hình hỗ trợ)."
  - title: "JS^2: Joint Scheduling and Speculative Decoding for Efficient Agentic LLM Inference"
    url: "https://arxiv.org/abs/2611.38629"
    kind: paper
    published: 2026-11-28
    note: "Preprint mới, chưa bình duyệt. Theo abstract: speculative decoding có thể làm xấu hiệu năng khi tải cao, nên cần phối hợp với lập lịch."
  - title: "EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty"
    url: "https://arxiv.org/abs/2401.15077"
    kind: paper
    published: 2024-01-26
  - title: "Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads"
    url: "https://arxiv.org/abs/2401.10774"
    kind: paper
    published: 2024-01-19
  - title: "Accelerating Large Language Model Decoding with Speculative Sampling"
    url: "https://arxiv.org/abs/2302.01318"
    kind: paper
    published: 2023-02-02
  - title: "Fast Inference from Transformers via Speculative Decoding"
    url: "https://arxiv.org/abs/2211.17192"
    kind: paper
    published: 2022-11-30
quiz:
  - q: "Speculative decoding có làm thay đổi phân phối đầu ra so với việc chỉ chạy mô hình đích không?"
    options:
      - "Có, đổi lấy tốc độ nên chất lượng giảm"
      - "Không, nhờ phép nhận/từ chối được thiết kế để giữ đúng phân phối của mô hình đích"
      - "Chỉ khi nhiệt độ lấy mẫu bằng 0"
      - "Chỉ khi mô hình nháp nhỏ hơn 1B"
    answer: 1
    explain: "Token nháp x được nhận với xác suất min(1, p(x)/q(x)); khi từ chối, lấy mẫu từ phần dư chuẩn hóa max(0, p−q). Cách này cho đầu ra có phân phối đúng bằng p. Paper gốc mô tả là 'without changing the distribution'."
  - q: "Mô hình nháp có tỉ lệ nhận alpha = 0,7 và nháp γ = 4 token mỗi bước. Số token trung bình mỗi lần chạy mô hình đích xấp xỉ bao nhiêu (giả định các token độc lập)?"
    options:
      - "Khoảng 1,0"
      - "Khoảng 2,8"
      - "Khoảng 4,0"
      - "Khoảng 5,0"
    answer: 1
    explain: "Công thức (1 − α^(γ+1)) / (1 − α) = (1 − 0,7^5) / 0,3 ≈ 2,77. Mô phỏng trong bài cho 2,775."
  - q: "Khi nào speculative decoding ít có lợi hoặc phản tác dụng?"
    options:
      - "Khi tải thấp và batch nhỏ"
      - "Khi hệ thống đã bị chặn bởi tính toán (batch lớn) và mô hình nháp ít được nhận"
      - "Khi dùng mô hình nháp cùng họ"
      - "Khi tạo văn bản ngắn"
    answer: 1
    explain: "Lợi ích đến từ việc decode bị chặn bởi băng thông nên chấm thêm vài token gần như miễn phí. Khi batch lớn, GPU đã bận tính toán; tính thêm token bị từ chối là lãng phí. Alpha thấp làm số token nhận được mỗi bước ít."
status: draft
last_verified: null
---

## Vì sao cần biết

Decode tuần tự: mỗi token cần một lần chạy mô hình, và với batch nhỏ GPU rảnh vì bị chặn bởi băng thông bộ nhớ (xem bài về [KV cache](/glossary/kv-cache) và [lượng tử hóa](/glossary/quantization)). Speculative decoding tận dụng chỗ rảnh đó để **giảm độ trễ** mà không đổi đầu ra. Đây là một trong số ít kỹ thuật tăng tốc "miễn phí về chất lượng", nên có mặt trong hầu hết framework phục vụ hiện đại, và là câu hỏi phỏng vấn quen thuộc.

## Trực giác

Hãy hình dung một biên tập viên giỏi (mô hình đích, chậm) và một thực tập sinh viết nhanh (mô hình nháp). Thực tập sinh viết nháp 4 từ liền; biên tập viên đọc cả 4 từ **một lượt** và gạch từ đầu tiên sai, giữ phần đúng phía trước. Nếu thực tập sinh đoán đúng nhiều, bài ra nhanh gấp mấy lần; nếu đoán sai, vẫn không tệ hơn nhiều so với tự viết, vì biên tập viên luôn tự sinh được ít nhất một từ đúng mỗi lượt.

## Cơ chế chi tiết

Mỗi bước:
1. Mô hình nháp sinh `γ` token `x₁..x_γ` tuần tự (rẻ).
2. Mô hình đích tính xác suất `p` cho cả `γ+1` vị trí trong **một** lần chạy song song.
3. Duyệt từ trái sang: nhận `xᵢ` với xác suất `min(1, pᵢ(xᵢ)/qᵢ(xᵢ))`. Gặp lần từ chối đầu tiên thì lấy một token thay thế từ phân phối phần dư `norm(max(0, p − q))` và dừng. Nếu nhận hết, tặng thêm một token từ vị trí cuối của mô hình đích.

Phép nhận/từ chối này bảo đảm đầu ra có đúng phân phối của mô hình đích (paper gốc: "without changing the distribution"; paper của DeepMind: "preserves the distribution of the target model within hardware numerics").

**Hiệu năng.** Gọi `α` là xác suất nhận một token nháp (giả định độc lập), số token trung bình mỗi lần chạy mô hình đích là

```
E[token/bước] = (1 − α^(γ+1)) / (1 − α)
tăng tốc ≈ E[token/bước] / (1 + γ·c)        với c = thời gian một bước nháp / thời gian một bước đích
```

Chọn `γ` là cân bằng giữa số token nhận thêm và chi phí nháp. Công bố gốc: 2-3 lần với T5-XXL (identical outputs), 2-2,5 lần với Chinchilla 70B trong cài đặt phân tán.

**Biến thể không cần mô hình nháp riêng.** Medusa thêm nhiều "đầu giải mã" lên mô hình gốc để dự đoán nhiều token và kiểm chứng bằng attention dạng cây. EAGLE dự đoán ở mức đặc trưng (lớp áp chót) thay vì token; abstract báo cáo tăng tốc độ trễ 2,7-3,5 lần cho LLaMA2-Chat 70B mà vẫn giữ phân phối.

```mermaid
sequenceDiagram
  participant D as Mô hình nháp (nhanh)
  participant T as Mô hình đích (chậm)
  D->>D: sinh γ token nháp
  D->>T: gửi γ token
  T->>T: một lần chạy song song, tính p tại mọi vị trí
  T-->>D: nhận k token đầu, thay token k+1 nếu bị từ chối
  Note over D,T: mỗi bước ra ít nhất 1 token
```

## Ví dụ chạy được

Mô phỏng thuần Python (CPU) kiểm chứng hai điều: đầu ra đúng phân phối đích, và công thức token mỗi bước.

```python
import random

random.seed(0)
V = 4
p = [0.50, 0.30, 0.15, 0.05]  # mô hình đích
q = [0.25, 0.25, 0.25, 0.25]  # mô hình nháp


def draw(d):
    return random.choices(range(V), d)[0]


def verify_one(p, q):
    x = draw(q)
    if random.random() < min(1.0, p[x] / q[x]):
        return x, True
    resid = [max(0.0, a - b) for a, b in zip(p, q)]
    z = sum(resid)
    return draw([r / z for r in resid]), False


N = 200_000
counts = [0] * V
for _ in range(N):
    counts[verify_one(p, q)[0]] += 1
print("p đích     :", p)
print("thực nghiệm:", [round(c / N, 3) for c in counts])

alpha = sum(min(a, b) for a, b in zip(p, q))
gamma = 4


def step(gamma):
    n = 0
    for _ in range(gamma):
        if not verify_one(p, q)[1]:
            return n + 1
        n += 1
    return n + 1


print(
    "token/bước:",
    round(sum(step(gamma) for _ in range(N)) / N, 3),
    "| công thức",
    round((1 - alpha ** (gamma + 1)) / (1 - alpha), 3),
)
```

Kết quả khi chạy (2026-12-01):

```
p đích     : [0.5, 0.3, 0.15, 0.05]
thực nghiệm: [0.5, 0.299, 0.151, 0.05]
token/bước: 2.775 | công thức 2.773
```

Với `alpha = 0,7` và `γ = 4`: tăng tốc ước tính 2,31 lần nếu chi phí nháp `c = 0,05`, còn 1,54 lần nếu `c = 0,2`. Mô phỏng này chỉ có một "vị trí"; mô hình thật có alpha thay đổi theo ngữ cảnh. Để dùng thật, bật tính năng trong framework bạn dùng (vLLM, Transformers `assistant_model`) và đo trên tải của bạn.

## Trong production

- **Chọn mô hình nháp**: cùng họ và cùng tokenizer với mô hình đích thường cho alpha cao; mô hình nháp quá lớn làm `c` tăng. Thử vài `γ`.
- **Chỉ đo hiệu quả bằng độ trễ thật**: alpha phụ thuộc loại tác vụ (mã, JSON và văn bản lặp thường nhận cao hơn).
- **Tải cao**: lợi ích giảm hoặc mất khi batch lớn, vì GPU đã bận tính toán. Preprint JS² trong Đọc thêm báo cáo đúng hiện tượng này với agent và đề xuất phối hợp với lập lịch.
- **Bộ nhớ**: mô hình nháp (hoặc đầu phụ) tốn thêm VRAM, cạnh tranh với KV cache.
- **Đầu ra có xác định**: với lấy mẫu `temperature = 0`, kết quả phải trùng với không dùng spec (sai khác nhỏ về số học có thể xảy ra giữa các kernel).

## Lỗi hay gặp

1. **Bật mặc định cho mọi dịch vụ** rồi thấy chậm hơn ở giờ cao điểm.
2. **Mô hình nháp khác tokenizer/miền** nên alpha thấp.
3. **Báo "tăng tốc 3×" từ benchmark batch 1** rồi áp dụng cho dịch vụ chạy batch lớn.
4. **Nhầm với "model cascade"** (dùng mô hình nhỏ trả lời thay mô hình lớn): speculative decoding không đổi đầu ra, cascade thì có.
5. **Quên chi phí bộ nhớ** của mô hình nháp trên GPU nhỏ.

## Câu hỏi phỏng vấn thường gặp

1. **Vì sao speculative decoding không làm đổi phân phối?** Gợi ý: nhận với xác suất `min(1, p/q)`, từ chối thì lấy từ phần dư chuẩn hóa; tổng hợp lại ra đúng `p`.
2. **Khi nào nó ít hiệu quả?** Gợi ý: batch lớn (đã bị chặn bởi tính toán), alpha thấp, mô hình nháp chậm; hệ thống đã bão hòa.
3. **So sánh mô hình nháp riêng, Medusa và EAGLE.** Gợi ý: nháp riêng cần bảo trì thêm một mô hình; Medusa thêm đầu giải mã và kiểm chứng dạng cây; EAGLE dự đoán ở mức đặc trưng để giảm bất định.
