---
title: "KV cache và PagedAttention: bộ nhớ quyết định số người dùng cùng lúc"
track: inference-optimization
order: 1
level: intermediate
prerequisites: []
est_minutes: 9
tags: [kv-cache, paged-attention, vllm, serving, memory, attention]
sources:
  - title: "vLLM documentation"
    url: "https://docs.vllm.ai/en/latest/"
    kind: official
    note: "Xem mục về prefix caching, gpu_memory_utilization và max_model_len cho phiên bản bạn dùng."
  - title: "Hugging Face Transformers: KV cache"
    url: "https://huggingface.co/docs/transformers/main/en/kv_cache"
    kind: official
  - title: "Routing and Cache Retention for Multi-Turn LLM Inference: Theory and Implementation"
    url: "https://arxiv.org/abs/2611.34584"
    kind: paper
    published: 2026-11-25
    note: "Preprint mới, chưa bình duyệt. Theo abstract: bàn về định tuyến và giữ KV cache giữa các lượt gọi của agent nhiều lượt."
  - title: "Efficient Memory Management for Large Language Model Serving with PagedAttention"
    url: "https://arxiv.org/abs/2309.06180"
    kind: paper
    published: 2023-09-12
  - title: "GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints"
    url: "https://arxiv.org/abs/2305.13245"
    kind: paper
    published: 2023-05-22
  - title: "Fast Transformer Decoding: One Write-Head is All You Need"
    url: "https://arxiv.org/abs/1911.02150"
    kind: paper
    published: 2019-11-06
quiz:
  - q: "Một mô hình có 32 lớp, 8 kv-head, head_dim 128, KV lưu fp16. Mỗi token tốn bao nhiêu byte KV cache?"
    options:
      - "32 KiB"
      - "128 KiB"
      - "512 KiB"
      - "2 MiB"
    answer: 1
    explain: "2 (K và V) × 32 lớp × 8 head × 128 chiều × 2 byte = 131.072 byte = 128 KiB mỗi token. Nhân với 8.192 token ra đúng 1 GiB cho một chuỗi."
  - q: "Vấn đề chính mà PagedAttention giải quyết là gì?"
    options:
      - "Làm phép attention chính xác hơn"
      - "Giảm lãng phí do phân mảnh và cấp phát theo độ dài tối đa của KV cache, để chứa được nhiều chuỗi hơn"
      - "Nén trọng số xuống 4 bit"
      - "Tăng độ dài ngữ cảnh tối đa mà mô hình được huấn luyện"
    answer: 1
    explain: "KV cache của mỗi yêu cầu lớn, thay đổi kích thước, nên cấp liền khối theo độ dài tối đa gây phân mảnh và lãng phí, giới hạn kích thước batch. Phân trang theo khối cố định cho phép cấp phát đúng nhu cầu và chia sẻ khối giữa các yêu cầu."
  - q: "Chuyển từ multi-head attention (MHA) sang grouped-query attention (GQA) với ít kv-head hơn tác động gì tới việc phục vụ?"
    options:
      - "Tăng KV cache mỗi token"
      - "Giảm KV cache mỗi token nên chứa được nhiều chuỗi/ngữ cảnh dài hơn trong cùng bộ nhớ"
      - "Không ảnh hưởng bộ nhớ, chỉ ảnh hưởng độ chính xác"
      - "Bắt buộc phải lượng tử hóa mô hình"
    answer: 1
    explain: "KV cache tỉ lệ với số kv-head. Giảm từ 32 xuống 8 kv-head giảm 4 lần dung lượng mỗi token. Paper GQA cho thấy chất lượng gần với MHA và tốc độ gần với MQA."
status: draft
last_verified: null
---

## Vì sao cần biết

Khi bạn chạy một LLM để phục vụ nhiều người, thứ hết trước thường không phải là phép tính mà là **bộ nhớ GPU**: trọng số chiếm một khoản cố định, phần còn lại chia cho [KV cache](/glossary/kv-cache) của từng yêu cầu. KV cache quyết định bạn xử lý được bao nhiêu yêu cầu đồng thời và ngữ cảnh dài tới đâu. Hiểu nó giúp bạn ước lượng sức chứa trước khi mua GPU hay đặt cờ cấu hình, và hiểu vì sao hai cấu hình trông giống nhau lại chênh nhau hàng chục lần về thông lượng.

## Trực giác

Khi sinh token thứ 1.000, attention cần *key* và *value* của 999 token trước. Tính lại mỗi lần thì lãng phí, nên ta **lưu** chúng: đó là KV cache. Đổi lại, ta trả bằng bộ nhớ: mỗi token mới thêm một lát K và V cho mọi lớp.

Giống một bãi đỗ xe: nếu dành sẵn cho mỗi xe một chỗ dài bằng xe dài nhất có thể, phần lớn chỗ bỏ trống mà người khác không được dùng. [PagedAttention](/glossary/paged-attention) chia bãi thành các ô nhỏ cố định, xe nào cần bao nhiêu ô thì cấp bấy nhiêu, các ô không cần liền nhau.

## Cơ chế chi tiết

**Dung lượng.** Với `L` lớp, `H_kv` kv-head, `d` chiều mỗi head, `b` byte mỗi phần tử:

```
KV mỗi token = 2 · L · H_kv · d · b
KV một chuỗi = KV mỗi token · số token
```

Số `H_kv` là đòn bẩy lớn nhất. Multi-query attention ([MQA](/glossary/mqa)) dùng một cặp K/V chung cho mọi head; [GQA](/glossary/gqa) là mức giữa: nhóm các query-head dùng chung một kv-head. Theo abstract, GQA cho chất lượng gần MHA với tốc độ gần MQA. DeepSeek-V2 theo hướng khác ([MLA](/glossary/mla)): nén KV thành vector tiềm ẩn.

**Vấn đề phân mảnh.** Số token cuối cùng của mỗi yêu cầu không biết trước. Hệ thống cấp liền khối theo độ dài tối đa sẽ lãng phí phần lớn. PagedAttention chia KV cache thành **khối** cố định (ví dụ 16 token); mỗi chuỗi có một **bảng khối** ánh xạ vị trí logic sang khối vật lý. Khối được cấp khi cần, trả lại khi xong. Các yêu cầu có chung tiền tố (system prompt, few-shot) có thể **chia sẻ khối** (copy-on-write khi lệch nhau).

```mermaid
flowchart LR
  subgraph Chuỗi A
    A1[token 0-15] --> A2[token 16-31] --> A3[token 32-40]
  end
  subgraph Bảng khối
    T[logic -> vật lý]
  end
  subgraph Bộ nhớ GPU
    B7[khối 7]
    B2[khối 2]
    B9[khối 9]
    B4[khối 4 chung tiền tố]
  end
  A1 --> T
  A2 --> T
  A3 --> T
  T --> B7
  T --> B2
  T --> B9
  T -.chia sẻ.-> B4
```

Theo abstract của paper, vLLM đạt "near-zero waste" trong KV cache và cải thiện thông lượng 2-4 lần so với FasterTransformer và Orca ở cùng độ trễ; cải thiện rõ hơn với chuỗi dài, mô hình lớn và thuật toán giải mã phức tạp.

## Ví dụ chạy được

Thuần Python, chạy trên CPU. Phần 1 tính KV cache; phần 2 mô phỏng 1.000 chuỗi có độ dài ngẫu nhiên 50-1.500 token để so cấp liền khối theo độ dài tối đa 4.096 với phân trang khối 16:

```python
import random


def kv_bytes_per_token(layers, kv_heads, head_dim, bytes_per_elem=2):
    return 2 * layers * kv_heads * head_dim * bytes_per_elem  # 2 = K và V


# Cấu hình giống Llama-3-8B (đối chiếu config.json của mô hình bạn dùng)
gqa = kv_bytes_per_token(layers=32, kv_heads=8, head_dim=128)
mha = kv_bytes_per_token(layers=32, kv_heads=32, head_dim=128)
for name, b in (("GQA 8 kv-head", gqa), ("MHA 32 kv-head", mha)):
    print(f"{name:<15} {b / 1024:6.0f} KiB/token | 8k ngữ cảnh: {b * 8192 / 2**30:5.2f} GiB/chuỗi")

random.seed(0)
MAX_LEN, BLOCK = 4096, 16
lens = [random.randint(50, 1500) for _ in range(1000)]
used = sum(lens)
contiguous = MAX_LEN * len(lens)
paged = sum(-(-n // BLOCK) * BLOCK for n in lens)
print(f"cấp liền khối  : lãng phí {1 - used / contiguous:5.1%}")
print(f"phân trang 16  : lãng phí {1 - used / paged:5.1%}")
```

Kết quả khi chạy (2026-12-01):

```
GQA 8 kv-head      128 KiB/token | 8k ngữ cảnh:  1.00 GiB/chuỗi
MHA 32 kv-head     512 KiB/token | 8k ngữ cảnh:  4.00 GiB/chuỗi
cấp liền khối  : lãng phí 81.3%
phân trang 16  : lãng phí  1.0%
```

Đây là mô phỏng với phân phối độ dài tự đặt, không phải đo trên vLLM; nó minh họa cơ chế. Áp dụng vào máy 8 GB VRAM: mô hình 8B ở 4 bit chiếm khoảng 4-5 GB, phần còn lại (trừ bộ nhớ làm việc) chỉ đủ KV cache cho vài chuỗi 8k. Đó là lý do ngữ cảnh dài trên máy nhỏ đắt.

## Trong production

- **Lập kế hoạch sức chứa**: số chuỗi đồng thời ≈ (VRAM dùng được − trọng số − bộ nhớ làm việc) / (KV mỗi token × độ dài trung bình). Tính trước, rồi đo.
- **Cờ cấu hình điển hình** trong vLLM: tỉ lệ VRAM cho phép dùng (`gpu_memory_utilization`) và độ dài ngữ cảnh tối đa (`max_model_len`). Tra tên và giá trị mặc định trong tài liệu phiên bản của bạn.
- **Prefix caching**: system prompt dài lặp lại giữa các yêu cầu được hưởng lợi lớn; nên giữ tiền tố ổn định, đặt nội dung thay đổi ở cuối.
- **Đánh đổi**: tăng `max_model_len` lấy đi chỗ của batch; lượng tử KV cache tiết kiệm bộ nhớ nhưng cần kiểm tra chất lượng.
- **Agent nhiều lượt**: KV của lượt trước có thể dùng lại nếu yêu cầu rơi vào cùng replica; định tuyến theo phiên có thể quan trọng (xem preprint trong Đọc thêm).

## Lỗi hay gặp

1. **Ước lượng sức chứa chỉ theo trọng số**, quên KV cache, rồi hết bộ nhớ khi tải tăng.
2. **Đặt `max_model_len` lớn "cho chắc"** làm giảm số yêu cầu đồng thời.
3. **Lẫn KV cache với cache kết quả**: KV cache chỉ tăng tốc *trong* một chuỗi hoặc tiền tố chung, không trả lời lại câu hỏi giống hệt.
4. **Prompt có phần đầu thay đổi** (timestamp, id ngẫu nhiên ở đầu) làm mất lợi ích prefix caching.
5. **Cho rằng GQA/MQA miễn phí về chất lượng**: chúng là đánh đổi được huấn luyện vào mô hình; đừng tự đổi kiến trúc của checkpoint có sẵn.

## Câu hỏi phỏng vấn thường gặp

1. **Tính KV cache cho mô hình X với ngữ cảnh N.** Gợi ý: `2 · L · H_kv · d · b · N`; nhấn mạnh `H_kv`, không phải số query-head.
2. **PagedAttention giải quyết gì và lấy ý tưởng từ đâu?** Gợi ý: phân mảnh/cấp phát theo độ dài tối đa; lấy từ bộ nhớ ảo và phân trang của hệ điều hành; còn cho phép chia sẻ tiền tố.
3. **Vì sao decode bị chặn bởi bộ nhớ, và KV cache liên quan thế nào?** Gợi ý: mỗi token mới phải đọc toàn bộ trọng số và KV của ngữ cảnh; KV càng lớn, càng nhiều byte phải đọc.
