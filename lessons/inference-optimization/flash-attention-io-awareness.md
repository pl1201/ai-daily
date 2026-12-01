---
title: "FlashAttention: tối ưu attention bằng cách bớt đọc ghi bộ nhớ"
track: inference-optimization
order: 5
level: advanced
prerequisites: [inference-optimization/kv-cache-and-paged-attention]
est_minutes: 9
tags: [flash-attention, attention, gpu, memory, tiling, long-context]
sources:
  - title: "PyTorch: scaled_dot_product_attention"
    url: "https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html"
    kind: official
    note: "Hàm dùng chung; chọn tự động kernel hiệu quả (kiểu Flash) khi phần cứng và kiểu dữ liệu cho phép."
  - title: "FlashAttention (kho mã chính thức)"
    url: "https://github.com/Dao-AILab/flash-attention"
    kind: official
  - title: "FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision"
    url: "https://arxiv.org/abs/2407.08608"
    kind: paper
    published: 2024-07-11
  - title: "FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning"
    url: "https://arxiv.org/abs/2307.08691"
    kind: paper
    published: 2023-07-17
  - title: "FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness"
    url: "https://arxiv.org/abs/2205.14135"
    kind: paper
    published: 2022-05-27
  - title: "Attention Is All You Need"
    url: "https://arxiv.org/abs/1706.03762"
    kind: paper
    published: 2017-06-12
quiz:
  - q: "FlashAttention nhanh hơn attention chuẩn chủ yếu nhờ điều gì?"
    options:
      - "Xấp xỉ attention để giảm số phép tính"
      - "Giảm số lần đọc/ghi giữa bộ nhớ HBM và SRAM trên chip bằng tiling, mà vẫn tính chính xác"
      - "Dùng độ chính xác 4 bit"
      - "Bỏ bớt các token xa"
    answer: 1
    explain: "Paper nhấn mạnh 'IO-aware': attention là phép bị chặn bởi băng thông; FlashAttention chia thành khối để làm việc trong SRAM, không dựng ma trận N×N trong HBM. Kết quả là attention chính xác (exact), không phải xấp xỉ."
  - q: "Điều gì cho phép tính softmax theo từng khối K/V mà không cần thấy cả hàng điểm số cùng lúc?"
    options:
      - "Dùng softmax xấp xỉ"
      - "Giữ giá trị lớn nhất chạy và tổng mũ chạy cho mỗi hàng, co giãn lại phần đã tích lũy khi giá trị lớn nhất đổi (online softmax)"
      - "Sắp xếp các token"
      - "Bỏ bước chuẩn hóa"
    answer: 1
    explain: "Với mỗi hàng giữ (max, tổng mũ, tích lũy đầu ra). Khi gặp khối mới có max lớn hơn, nhân phần đã có với exp(max_cũ − max_mới). Kết quả trùng với softmax đầy đủ."
  - q: "Với decode từng token (batch nhỏ, ngữ cảnh dài), phần nào thường chi phối thời gian của attention?"
    options:
      - "Tính toán của phép nhân ma trận"
      - "Đọc KV cache từ bộ nhớ"
      - "Chuẩn hóa layernorm"
      - "Tokenizer"
    answer: 1
    explain: "Mỗi token mới chỉ có một query nhưng phải đọc toàn bộ K và V của ngữ cảnh; khi đó bị chặn bởi băng thông bộ nhớ. Vì vậy GQA/MQA, lượng tử KV và kernel decode chuyên dụng giúp ích."
status: draft
last_verified: null
---

## Vì sao cần biết

Attention chuẩn có chi phí bộ nhớ và thời gian tăng theo bình phương độ dài chuỗi, và quan trọng hơn: nó bị chặn bởi **số lần đọc ghi bộ nhớ**, không phải số phép tính. Hiểu điều này giải thích vì sao ngữ cảnh dài khả thi trên GPU hiện nay, vì sao `scaled_dot_product_attention` của PyTorch nhanh hơn tự viết, và cho bạn khung tư duy "IO-aware" áp dụng cho nhiều tối ưu khác.

## Trực giác

GPU có hai cấp nhớ: **HBM** (lớn, chậm tương đối) và **SRAM** trên chip (nhỏ, rất nhanh). Attention chuẩn viết ma trận điểm `N×N` ra HBM, đọc lại để softmax, ghi lại, đọc lại để nhân với V. Mỗi lượt đi về là một chuyến chở hàng đắt đỏ. [FlashAttention](/glossary/flash-attention) làm theo kiểu "nấu từng mẻ nhỏ trong bếp (SRAM), không mang cả kho ra bàn": chia Q, K, V thành khối vừa SRAM, tính xong khối nào dùng luôn, và không bao giờ lưu ma trận `N×N`.

## Cơ chế chi tiết

Attention: `O = softmax(QKᵀ/√d)·V` (Vaswani et al.). Bản chuẩn: tính `S = QKᵀ` (N×N), `P = softmax(S)`, `O = PV`; ba bước đều đọc/ghi HBM.

Vấn đề của tiling là softmax cần cả hàng. **Online softmax** giải quyết: với mỗi hàng giữ ba đại lượng khi duyệt các khối K/V:

```
m  = max chạy của điểm số
l  = tổng exp(s − m) chạy
o  = tích lũy Σ exp(s − m) · v
khi vào khối mới: m' = max(m, max(khối)),  o ← o·exp(m−m') + Σ exp(s−m')·v,  l ← l·exp(m−m') + Σ exp(s−m')
cuối: O = o / l
```

Kết quả **chính xác** (không xấp xỉ), nhưng số lần truy cập HBM giảm. Theo abstract: FlashAttention "requires fewer HBM accesses than standard attention, and is optimal for a range of SRAM sizes"; đo được tăng tốc end-to-end (ví dụ 3 lần cho GPT-2 độ dài 1K) và giảm bộ nhớ từ bậc hai xuống tuyến tính theo độ dài chuỗi. FlashAttention-2 cải thiện phân chia công việc và song song hóa; FlashAttention-3 tận dụng tính bất đồng bộ và độ chính xác thấp trên GPU Hopper (theo abstract, FA-2 chỉ đạt khoảng 35% mức sử dụng trên H100).

```mermaid
flowchart LR
  subgraph HBM[HBM: lớn, chậm]
    Q[Q] 
    K[K]
    V[V]
    O[O]
  end
  subgraph SRAM[SRAM trên chip: nhỏ, nhanh]
    T[Khối Qi, Kj, Vj\nsoftmax trực tuyến\nm, l, o]
  end
  Q --> T
  K --> T
  V --> T
  T --> O
```

**Với decode.** Mỗi bước chỉ có một query nên không có ma trận `N×N` lớn; vấn đề là đọc toàn bộ [KV cache](/glossary/kv-cache). Do đó hiệu quả đến từ kernel decode chuyên dụng, [GQA](/glossary/gqa)/MQA và lượng tử KV, không phải từ tiling theo hàng query.

## Ví dụ chạy được

Chạy trên CPU với numpy (`pip install numpy`). Bản tiling dùng online softmax cho kết quả trùng bản chuẩn và không dựng ma trận `N×N`:

```python
import numpy as np

rng = np.random.default_rng(0)
N, d, BLOCK = 1024, 64, 128
INV = np.float32(1 / np.sqrt(d))
Q, K, V = (rng.standard_normal((N, d)).astype(np.float32) for _ in range(3))


def naive(Q, K, V):
    S = Q @ K.T * INV  # N x N
    P = np.exp(S - S.max(axis=1, keepdims=True))
    return (P / P.sum(axis=1, keepdims=True)) @ V


def tiled(Q, K, V, block=BLOCK):
    m = np.full(N, -np.inf, dtype=np.float32)  # max chạy
    l = np.zeros(N, dtype=np.float32)  # tổng mũ chạy
    acc = np.zeros((N, d), dtype=np.float32)
    for j in range(0, N, block):
        S = Q @ K[j : j + block].T * INV  # chỉ N x block
        m_new = np.maximum(m, S.max(axis=1))
        scale = np.exp(m - m_new)
        P = np.exp(S - m_new[:, None])
        l = l * scale + P.sum(axis=1)
        acc = acc * scale[:, None] + P @ V[j : j + block]
        m = m_new
    return acc / l[:, None]


print("sai khác lớn nhất:", float(np.abs(naive(Q, K, V) - tiled(Q, K, V)).max()))
print(
    f"bộ nhớ trung gian: naive {N * N * 4 / 2**20:.1f} MiB | tiled {N * BLOCK * 4 / 2**20:.2f} MiB"
)
```

Kết quả khi chạy (2026-12-01):

```
sai khác lớn nhất: 3.2782554626464844e-07
bộ nhớ trung gian: naive 4.0 MiB | tiled 0.50 MiB
```

Hai bản khác nhau cỡ sai số float32. Đây chỉ minh họa thuật toán trên CPU; lợi ích tốc độ thật nằm ở kernel GPU kiểm soát SRAM, nên đừng tự viết lại: dùng `torch.nn.functional.scaled_dot_product_attention` hoặc thư viện `flash-attn`.

## Trong production

- **Dùng kernel có sẵn**: SDPA của PyTorch chọn cài đặt tối ưu theo phần cứng, kiểu dữ liệu và mặt nạ. Kiểm tra bản đang chọn khi tốc độ không như kỳ vọng.
- **Ngữ cảnh dài**: FlashAttention làm bộ nhớ của attention tuyến tính theo độ dài, nhưng KV cache vẫn tuyến tính theo độ dài và theo số kv-head (xem bài KV cache).
- **Phần cứng**: bản mới nhất tối ưu cho GPU đời mới; GPU cũ có thể chỉ dùng được bản cũ hơn hoặc kernel khác. Tra bảng hỗ trợ của thư viện.
- **Độ chính xác**: kết quả chính xác nhưng thứ tự cộng khác nên khác chuẩn ở cỡ sai số số học; đừng so bằng `==`.

## Lỗi hay gặp

1. **Nghĩ FlashAttention là attention xấp xỉ** và giảm chất lượng. Nó chính xác.
2. **Mong nó tăng tốc decode batch nhỏ** như prefill; nút thắt ở đó là đọc KV cache.
3. **Tự viết attention bằng các phép PyTorch rời** rồi ngạc nhiên vì hết bộ nhớ ở ngữ cảnh dài.
4. **Quên mặt nạ/padding đặc biệt** không được kernel hỗ trợ nên rơi về đường chậm.
5. **So sánh tốc độ mà không cố định kiểu dữ liệu** (fp16 vs [bf16](/glossary/bf16) vs fp32).

## Câu hỏi phỏng vấn thường gặp

1. **Vì sao attention chuẩn chậm dù FLOPs không quá lớn?** Gợi ý: bị chặn bởi băng thông HBM; ghi/đọc ma trận N×N nhiều lần.
2. **Online softmax là gì?** Gợi ý: giữ max chạy và tổng chạy, co giãn lại phần tích lũy khi max đổi; cho kết quả đúng mà không cần cả hàng.
3. **FlashAttention giúp gì cho prefill và decode?** Gợi ý: giúp nhiều ở prefill/huấn luyện (ma trận lớn); decode bị chặn bởi đọc KV, cần kernel decode, GQA, lượng tử KV.
