---
title: "MHA, MQA, GQA, MLA: biến thể attention và cái giá lên KV cache"
track: ai-ml-foundations
order: 2
level: intermediate
prerequisites: [ai-ml-foundations/transformer-compute-and-memory]
est_minutes: 9
tags: [attention, gqa, mqa, mla, kv-cache, architecture]
sources:
  - title: "Hugging Face Transformers: Llama model (cấu hình num_key_value_heads)"
    url: "https://huggingface.co/docs/transformers/main/en/model_doc/llama"
    kind: official
    note: "Tham số cho biết mô hình dùng MHA, MQA hay GQA."
  - title: "QK-Normed MLA: QK normalization without full key caching"
    url: "https://arxiv.org/abs/2606.16310"
    kind: paper
    published: 2026-06-15
    note: "Preprint mới, chưa bình duyệt. Theo abstract: chỉ ra chuẩn hóa QK có thể kết hợp với MLA mà vẫn giữ đường giải mã dùng trạng thái tiềm ẩn."
  - title: "DeepSeek-V2: A Strong, Economical, and Efficient Mixture-of-Experts Language Model"
    url: "https://arxiv.org/abs/2405.04434"
    kind: paper
    published: 2024-05-07
  - title: "GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints"
    url: "https://arxiv.org/abs/2305.13245"
    kind: paper
    published: 2023-05-22
  - title: "Fast Transformer Decoding: One Write-Head is All You Need"
    url: "https://arxiv.org/abs/1911.02150"
    kind: paper
    published: 2019-11-06
quiz:
  - q: "Multi-query attention (MQA) khác multi-head attention (MHA) ở chỗ nào?"
    options:
      - "MQA có ít query-head hơn"
      - "MQA dùng chung một cặp key/value cho mọi query-head, làm KV cache nhỏ đi nhiều"
      - "MQA bỏ phép softmax"
      - "MQA dùng nhiều lớp hơn"
    answer: 1
    explain: "Trong MQA mọi head chia sẻ keys và values, giảm kích thước các tensor này mà decode phải đọc lặp lại; paper gốc nêu đúng lý do băng thông bộ nhớ."
  - q: "Mô hình có 32 query-head và `num_key_value_heads = 8` dùng loại attention nào, và KV cache so với MHA?"
    options:
      - "MHA, bằng nhau"
      - "GQA, nhỏ hơn 4 lần"
      - "MQA, nhỏ hơn 32 lần"
      - "GQA, lớn hơn 4 lần"
    answer: 1
    explain: "Số kv-head nằm giữa 1 và số query-head nên là GQA; 32 chia 8 = 4 query-head dùng chung một kv-head, nên KV cache bằng 1/4 của MHA."
  - q: "Ý tưởng chính của Multi-head Latent Attention (MLA) trong DeepSeek-V2 là gì?"
    options:
      - "Tăng số head lên gấp đôi"
      - "Nén KV thành một vector tiềm ẩn thấp chiều để cache, giảm mạnh KV cache khi giải mã"
      - "Bỏ KV cache hoàn toàn"
      - "Chỉ attention các token đầu"
    answer: 1
    explain: "Theo abstract: MLA bảo đảm suy luận hiệu quả bằng cách nén đáng kể KV cache thành vector tiềm ẩn."
status: draft
last_verified: null
---

## Vì sao cần biết

Khi bạn đọc cấu hình của một mô hình mở (Llama, Mistral, Qwen, DeepSeek…), trường `num_key_value_heads` hay thuật ngữ "[MLA](/glossary/mla)" quyết định mô hình ăn bao nhiêu [KV cache](/glossary/kv-cache), tức là phục vụ được bao nhiêu người dùng hay ngữ cảnh dài tới đâu trên một GPU. Hiểu các biến thể attention giúp bạn ước lượng sức chứa và hiểu vì sao các mô hình đời mới đều bỏ MHA thuần.

## Trực giác

Trong attention, mỗi "người hỏi" (query-head) cần tra cứu một "thư viện" (K và V). MHA: mỗi người hỏi có thư viện riêng, chính xác nhưng kho khổng lồ. [MQA](/glossary/mqa): tất cả dùng chung một thư viện, kho nhỏ nhưng ít góc nhìn. [GQA](/glossary/gqa): chia người hỏi thành nhóm, mỗi nhóm một thư viện: điểm giữa. MLA: giữ một bản "nén" của thư viện và giải nén khi cần.

## Cơ chế chi tiết

Với `H` query-head và `H_kv` kv-head (`H_kv` chia hết `H`):

| Biến thể | `H_kv` | KV cache mỗi token so với MHA |
| --- | --- | --- |
| MHA | `H` | 1× |
| GQA | `1 < H_kv < H` | `H_kv / H` |
| MQA | 1 | `1 / H` |
| MLA | nén thành vector tiềm ẩn | theo kích thước vector tiềm ẩn |

**MQA** (Shazeer, 2019): chia sẻ K/V giữa mọi head, vì suy luận tăng dần chậm do chi phí băng thông bộ nhớ khi tải lặp lại các tensor K/V lớn. **GQA**: một phép tổng quát hóa với số kv-head trung gian; paper còn đưa công thức "uptrain" checkpoint MHA sang MQA bằng 5% tính toán tiền huấn luyện gốc, và cho thấy GQA đạt chất lượng gần MHA với tốc độ gần MQA. **MLA** (DeepSeek-V2): nén KV thành vector tiềm ẩn; abstract báo cáo mô hình 236B tham số tổng, 21B kích hoạt mỗi token, ngữ cảnh 128K. Một preprint (QK-Normed MLA) chỉ ra cách kết hợp chuẩn hóa QK với MLA mà vẫn chỉ cần cache trạng thái tiềm ẩn.

Điều không đổi: chi phí tính toán attention theo số query-head hầu như giữ nguyên; cái giảm là **bộ nhớ và băng thông cho KV**, đúng nút thắt của decode.

```mermaid
flowchart TB
  subgraph MHA[MHA: 8 query-head, 8 kv-head]
    q1[q1] --> kv1[kv1]
    q2[q2] --> kv2[kv2]
    q8[...q8] --> kv8[kv8]
  end
  subgraph GQA[GQA: 8 query-head, 2 kv-head]
    g1[q1..q4] --> gk1[kv1]
    g2[q5..q8] --> gk2[kv2]
  end
  subgraph MQA[MQA: 8 query-head, 1 kv-head]
    m[q1..q8] --> mk[kv1]
  end
```

## Ví dụ chạy được

Cài đặt attention nhân quả hỗ trợ cả ba (cần numpy), kiểm tra kích thước KV và tính chất "GQA bằng MHA khi nhân bản K/V":

```python
import numpy as np

rng = np.random.default_rng(0)


def attention(x, Wq, Wk, Wv, n_heads, n_kv_heads):
    """n_kv_heads = n_heads: MHA; = 1: MQA; ở giữa: GQA."""
    T, d_model = x.shape
    hd = d_model // n_heads
    q = (x @ Wq).reshape(T, n_heads, hd)
    k = (x @ Wk).reshape(T, n_kv_heads, hd)
    v = (x @ Wv).reshape(T, n_kv_heads, hd)
    group = n_heads // n_kv_heads  # số query-head dùng chung một kv-head
    out = np.zeros_like(q)
    mask = np.triu(np.full((T, T), -np.inf), 1)
    for h in range(n_heads):
        kv = h // group
        s = q[:, h] @ k[:, kv].T / np.sqrt(hd) + mask
        p = np.exp(s - s.max(axis=1, keepdims=True))
        out[:, h] = (p / p.sum(axis=1, keepdims=True)) @ v[:, kv]
    return out.reshape(T, d_model)


T, d_model, n_heads = 16, 64, 8
hd = d_model // n_heads
x = rng.standard_normal((T, d_model))
Wq = rng.standard_normal((d_model, d_model)) * 0.1
for n_kv in (8, 2, 1):
    Wk = rng.standard_normal((d_model, n_kv * hd)) * 0.1
    Wv = rng.standard_normal((d_model, n_kv * hd)) * 0.1
    y = attention(x, Wq, Wk, Wv, n_heads, n_kv)
    kv_bytes = 2 * n_kv * hd * 2  # K và V, fp16, mỗi token mỗi lớp
    name = {8: "MHA", 2: "GQA", 1: "MQA"}[n_kv]
    print(f"{name} kv_heads={n_kv}: đầu ra {y.shape}, KV/token/lớp = {kv_bytes} byte")

Wk2 = rng.standard_normal((d_model, 2 * hd)) * 0.1
Wv2 = rng.standard_normal((d_model, 2 * hd)) * 0.1
y_gqa = attention(x, Wq, Wk2, Wv2, 8, 2)
Wk_rep = np.repeat(Wk2.reshape(d_model, 2, hd), 4, axis=1).reshape(d_model, 8 * hd)
Wv_rep = np.repeat(Wv2.reshape(d_model, 2, hd), 4, axis=1).reshape(d_model, 8 * hd)
y_mha = attention(x, Wq, Wk_rep, Wv_rep, 8, 8)
print("GQA(2 kv-head) == MHA với K,V nhân bản:", bool(np.allclose(y_gqa, y_mha)))
```

Kết quả khi chạy (2026-12-01):

```
MHA kv_heads=8: đầu ra (16, 64), KV/token/lớp = 256 byte
GQA kv_heads=2: đầu ra (16, 64), KV/token/lớp = 64 byte
MQA kv_heads=1: đầu ra (16, 64), KV/token/lớp = 32 byte
GQA(2 kv-head) == MHA với K,V nhân bản: True
```

Dòng cuối cho thấy GQA là MHA với ràng buộc "các head trong nhóm có chung K/V": chỉ khác ở tham số được chia sẻ, nên giảm được bộ nhớ mà không đổi cấu trúc tính toán.

## Trong production

- **Đọc cấu hình** (`num_attention_heads` so với `num_key_value_heads`) để tính KV cache trước khi triển khai; công thức ở bài KV cache.
- **Đổi checkpoint MHA thành GQA** cần "uptraining" một lượng tính toán nhỏ (theo paper GQA), không phải thay đổi miễn phí.
- **MLA** cần kernel/engine hỗ trợ; kiểm tra framework phục vụ bạn dùng.
- **Ảnh hưởng chất lượng**: GQA đã thành mặc định ở nhiều mô hình vì chất lượng gần MHA; MQA thuần có thể giảm chất lượng (theo paper GQA).
- **Với đánh giá ngữ cảnh dài**, kiểm tra thực nghiệm, không suy từ kiến trúc.

## Lỗi hay gặp

1. **Tính KV cache theo số query-head** thay vì kv-head (quá to hàng chục lần).
2. **Nghĩ GQA làm giảm tính toán attention**; nó giảm bộ nhớ/băng thông KV.
3. **Chuyển đổi kiến trúc checkpoint rồi dùng ngay** không uptrain.
4. **Nhầm MLA với nén sau huấn luyện**; nó là phần của kiến trúc được huấn luyện.
5. **Bỏ qua việc kernel/engine có hỗ trợ biến thể hay không.**

## Câu hỏi phỏng vấn thường gặp

1. **So sánh MHA, MQA, GQA.** Gợi ý: số kv-head; bộ nhớ KV; chất lượng/tốc độ đánh đổi; GQA ở giữa.
2. **Vì sao các mô hình mới dùng GQA?** Gợi ý: giảm KV cache và băng thông ở decode với suy giảm chất lượng nhỏ.
3. **MLA khác GQA ra sao?** Gợi ý: GQA chia sẻ K/V giữa nhóm head; MLA nén KV thành vector tiềm ẩn rồi khôi phục khi cần.
