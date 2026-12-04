---
title: "Linear attention và delta rule: từ cộng dồn tới ghi đè có chọn lọc"
domain: ai
level: advanced
weeks: 3
status: draft
last_verified: null
outcome: "Tự giải thích vì sao linear attention khó truy hồi thông tin, delta rule sửa điều đó thế nào, tự cài cả dạng hồi quy lẫn dạng theo khối và chứng minh chúng cho cùng kết quả."
prerequisites:
  - ai-ml-foundations/transformer-compute-and-memory
  - inference-optimization/kv-cache-and-paged-attention
paper:
  title: "Parallelizing Linear Transformers with the Delta Rule over Sequence Length"
  url: "https://arxiv.org/abs/2406.06484"
  published: 2024-06-10
  authors: "Songlin Yang, Bailin Wang, Yu Zhang, Yikang Shen, Yoon Kim"
related:
  - title: "Gated Delta Networks: Improving Mamba2 with Delta Rule"
    url: "https://arxiv.org/abs/2412.06464"
    kind: paper
    published: 2024-12-09
    note: "Bước tiếp theo: kết hợp cổng (xóa nhanh bộ nhớ) với delta rule (cập nhật có chọn lọc)."
  - title: "Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention"
    url: "https://arxiv.org/abs/2006.16236"
    kind: paper
    published: 2020-06-29
    note: "Gốc của linear attention: viết attention thành tích các feature map, nhờ tính kết hợp mà chi phí từ O(N^2) xuống O(N)."
code:
  - title: "delta_rule_recurrence: dạng hồi quy từng bước"
    url: "https://github.com/fla-org/flash-linear-attention/blob/39f2d4029eb29a16d963b39dda20a2a0cfdad0f7/fla/ops/delta_rule/naive.py#L12-L37"
    note: "Repo fla-org/flash-linear-attention (giấy phép MIT), ghim ở commit 39f2d40 (2026-04-06)."
    questions:
      - "Dòng 32: `_v - (S * _k[..., None]).sum(-2)` tính S^T k. Vì sao trừ đi phần này lại biến phép cộng thành phép ghi đè?"
      - "Dòng 19 nhân q với d_k^-0.5. Bỏ đi thì kết quả ở bước 2 của bài tập (ghi đè) có còn đúng không?"
      - "S có kích thước (d_k, d_v) và không lớn lên theo độ dài chuỗi. So với KV cache, bộ nhớ khi suy luận thay đổi thế nào?"
  - title: "delta_rule_chunkwise: song song hóa theo khối"
    url: "https://github.com/fla-org/flash-linear-attention/blob/39f2d4029eb29a16d963b39dda20a2a0cfdad0f7/fla/ops/delta_rule/naive.py#L40-L70"
    note: "Cùng commit. Đây là ý tưởng trong paper ở dạng dễ đọc nhất (trước khi viết thành kernel)."
    questions:
      - "Dòng 53-55 dựng ma trận gì? Liên hệ với (I + tril(diag(beta) K K^T))^-1 trong bài tập."
      - "Vì sao u_i (dòng 65) phải trừ w_i @ S, tức phần mà bộ nhớ đầu khối đã nhớ?"
      - "Trong một khối, phần nào là phép nhân ma trận (nhanh trên GPU) và phần nào còn tuần tự?"
ladder:
  - level: 1
    question: "Linear attention giải quyết vấn đề gì của softmax attention, và nó trả giá bằng gì?"
    done_when: "Bạn nói được bằng một đoạn, không cần nhìn tài liệu: chi phí, bộ nhớ trạng thái cố định, và điểm yếu khi truy hồi."
  - level: 2
    question: "Vì sao phép cập nhật cộng dồn S += k v^T gây nhiễu khi truy hồi? Paper dùng tác vụ hay bảng nào để cho thấy điều này?"
    done_when: "Bạn chỉ ra được đúng mục, bảng hoặc hình trong paper."
  - level: 3
    question: "Dẫn từng bước công thức delta rule: từ 'đọc giá trị cũ của khóa k' tới 'ghi đè một phần bằng beta'."
    done_when: "Bạn tự viết lại công thức cập nhật S trên giấy và giải thích vai trò của beta và của việc chuẩn hóa k."
  - level: 4
    question: "Khi nào delta rule kém hơn linear attention hoặc softmax attention? Chi phí huấn luyện song song được giải quyết ra sao?"
    done_when: "Bạn nêu được ít nhất hai đánh đổi, và giải thích ý tưởng song song hóa theo khối bằng lời của mình."
  - level: 5
    question: "Gated DeltaNet thêm cổng vào delta rule. Bạn sẽ thử thay đổi gì tiếp theo, và đo bằng thí nghiệm nào?"
    done_when: "Bạn có một câu hỏi nghiên cứu nhỏ của riêng mình, kèm một thí nghiệm chạy được trên CPU."
---

## Bản đồ

Softmax attention nhớ mọi token (KV cache lớn dần theo độ dài chuỗi). Linear attention nén toàn bộ quá khứ vào một ma trận trạng thái cố định $S$, cập nhật bằng phép cộng $S_t = S_{t-1} + k_t v_t^\top$: rẻ, nhưng không bao giờ xóa, nên thông tin cũ và mới trộn vào nhau. Delta rule thay phép cộng bằng phép "đọc giá trị đang nhớ cho khóa $k_t$, rồi sửa một phần về giá trị mới", nhờ đó bộ nhớ có thể ghi đè.

Lộ trình gợi ý (3 tuần, khoảng 45-60 phút mỗi buổi tối):

- **Tuần 1:** đọc paper Transformers are RNNs (mục về linear attention), rồi mục giới thiệu và phần đặt vấn đề của paper DeltaNet. Hỏi gia sư bậc 1-2.
- **Tuần 2:** đọc phần thuật toán của paper DeltaNet, hỏi gia sư bậc 3-4, đọc hai hàm trong `naive.py` theo câu hỏi bên dưới.
- **Tuần 3:** tự cài lại, so với lời giải mẫu, viết bài phân tích, đọc Gated DeltaNet để trả lời bậc 5.

## Tự cài lại

Cài ba hàm bằng numpy (không cần GPU), rồi chạy phần kiểm tra ở cuối. Mỗi hàm chỉ vài dòng; khó ở chỗ hiểu, không ở chỗ gõ.

```python
import numpy as np


def linear_attention_recurrent(q, k, v):
    """S_t = S_{t-1} + k_t v_t^T ; o_t = q_t S_t."""
    raise NotImplementedError


def delta_rule_recurrent(q, k, v, beta):
    """u_t = beta_t (v_t - S_{t-1}^T k_t) ; S_t = S_{t-1} + k_t u_t^T ; o_t = q_t S_t."""
    raise NotImplementedError


def delta_rule_chunkwise(q, k, v, beta, chunk=4):
    """Cùng kết quả với delta_rule_recurrent nhưng mỗi khối dùng T = (I + tril(diag(beta) K K^T, -1))^-1."""
    raise NotImplementedError


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    q, k, v = rng.normal(size=(16, 8)), rng.normal(size=(16, 8)), rng.normal(size=(16, 4))
    k = k / np.linalg.norm(k, axis=1, keepdims=True)
    beta = rng.uniform(0.1, 0.9, size=16)
    assert np.allclose(delta_rule_recurrent(q, k, v, beta), delta_rule_chunkwise(q, k, v, beta))
    print("delta rule: hồi quy = theo khối")
```

Lời giải mẫu (`deepdives/linear-attention-delta-rule_solution.py`) kiểm ba điều bằng `assert` và in ra:

```
1. linear attention: song song = hồi quy (sai khác lớn nhất 7.1e-15)
2. ghi hai giá trị vào cùng một khóa rồi đọc lại: linear attention = [1. 1. 0. 0.], delta rule = [-0.  1.  0.  0.]
3. delta rule: hồi quy = theo khối 4 bước (sai khác lớn nhất 1.1e-15)
```

Dòng 2 là ý chính của cả gói: cùng một khóa, linear attention trả về **tổng** hai giá trị đã ghi, còn delta rule trả về **giá trị mới nhất**.

## Gợi ý viết bài

Một bài phân tích tốt cho chủ đề này nên có: một ví dụ ghi đè nhỏ như dòng 2 ở trên (người đọc thấy ngay vấn đề), công thức delta rule tự dẫn lại, giải thích ma trận $T$ trong dạng theo khối bằng lời, và một giới hạn bạn tự kiểm (ví dụ: không chuẩn hóa $k$ thì điều gì xảy ra).
