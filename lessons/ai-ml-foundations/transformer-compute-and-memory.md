---
title: "Transformer trên GPU: tính toán hay bộ nhớ mới là nút thắt"
track: ai-ml-foundations
order: 1
level: intermediate
prerequisites: []
est_minutes: 9
tags: [transformer, roofline, memory-bandwidth, arithmetic-intensity, inference, gpu]
sources:
  - title: "NVIDIA: GPU Performance Background User's Guide"
    url: "https://docs.nvidia.com/deeplearning/performance/dl-performance-gpu-background/index.html"
    kind: official
    note: "Giải thích arithmetic intensity và khi nào phép toán bị chặn bởi băng thông hay tính toán."
  - title: "LLM Inference Unveiled: Survey and Roofline Model Insights"
    url: "https://arxiv.org/abs/2402.16363"
    kind: paper
    published: 2024-02-26
  - title: "Efficiently Scaling Transformer Inference"
    url: "https://arxiv.org/abs/2211.05102"
    kind: paper
    published: 2022-11-09
  - title: "Attention Is All You Need"
    url: "https://arxiv.org/abs/1706.03762"
    kind: paper
    published: 2017-06-12
quiz:
  - q: "Ở batch 1, mỗi token decode của mô hình 8B fp16 phải đọc xấp xỉ bao nhiêu byte trọng số và vì sao đó là nút thắt?"
    options:
      - "Khoảng 16 GB; GPU phải đọc gần như toàn bộ trọng số cho mỗi token nên bị chặn bởi băng thông bộ nhớ"
      - "Khoảng 16 MB; vì chỉ cần một phần nhỏ trọng số"
      - "Khoảng 1 GB; vì chỉ đọc embedding"
      - "Không đọc gì vì trọng số nằm trong thanh ghi"
    answer: 0
    explain: "8 tỉ tham số × 2 byte = 16 GB. Mỗi token đi qua mọi lớp nên cần đọc gần như toàn bộ trọng số; thời gian đọc (16 GB chia băng thông) lớn hơn hẳn thời gian tính toán ở batch nhỏ."
  - q: "Arithmetic intensity (cường độ số học) của một phép toán là gì?"
    options:
      - "Số lõi của GPU"
      - "Số phép tính dấu phẩy động thực hiện trên mỗi byte dữ liệu đọc/ghi từ bộ nhớ"
      - "Tốc độ xung nhịp"
      - "Số lớp của mô hình"
    answer: 1
    explain: "FLOP chia byte. Phép toán có cường độ thấp hơn mức cân bằng của phần cứng (tỉ lệ FLOP/s trên byte/s) bị chặn bởi băng thông; cao hơn thì bị chặn bởi tính toán."
  - q: "Vì sao tăng batch size thường tăng thông lượng decode gần như 'miễn phí' cho tới một điểm?"
    options:
      - "Vì mô hình nhỏ đi"
      - "Vì trọng số chỉ đọc một lần cho cả batch, nên thêm yêu cầu tăng tính toán mà gần như không tăng lượng byte đọc, cho tới khi chuyển sang bị chặn bởi tính toán"
      - "Vì KV cache biến mất"
      - "Vì GPU tự nén trọng số"
    answer: 1
    explain: "Chi phí đọc trọng số được chia cho cả batch. Điểm hòa vốn (batch ~67 trong ví dụ của bài) là nơi thời gian tính toán bằng thời gian đọc; sau đó thêm batch tăng độ trễ."
status: draft
last_verified: null
---

## Vì sao cần biết

"Mô hình 8B chạy được bao nhiêu token mỗi giây trên GPU của tôi?" là câu hỏi hằng ngày. Trả lời đúng cần một mô hình đơn giản: một phép toán chạy nhanh bằng **số nhỏ hơn** của hai giới hạn, tính toán hoặc băng thông bộ nhớ. Với LLM sinh từng token, giới hạn gần như luôn là băng thông. Nắm điều này giải thích vì sao [lượng tử hóa](/glossary/quantization) giúp decode, vì sao batch lớn tăng thông lượng, và tại sao đổi GPU nhiều TFLOPs hơn mà ít băng thông hơn lại không nhanh hơn.

## Trực giác

Một quầy bếp với đầu bếp rất nhanh (tính toán) nhưng kho nguyên liệu ở xa và chỉ có một băng chuyền chở (băng thông). Nấu một món cho một khách: đầu bếp ngồi chờ băng chuyền. Nấu cùng lúc cho 64 khách dùng chung một chuyến nguyên liệu: đầu bếp bận hẳn, băng chuyền vẫn chỉ chạy một chuyến. Decode batch 1 là trường hợp đầu; batch lớn là trường hợp sau.

## Cơ chế chi tiết

**Hai đại lượng.** Mỗi token đi qua toàn bộ mô hình. Với `N` tham số:
- **Tính toán**: xấp xỉ `2N` FLOP mỗi token (một nhân và một cộng cho mỗi tham số, bỏ qua phần attention theo độ dài ngữ cảnh).
- **Bộ nhớ**: phải đọc trọng số (`N × byte mỗi tham số`) và [KV cache](/glossary/kv-cache) của ngữ cảnh.

**[Arithmetic intensity](/glossary/arithmetic-intensity).** FLOP chia byte. Phần cứng có mức cân bằng = (FLOP/s đỉnh) / (byte/s đỉnh). Phép toán có cường độ dưới mức đó bị chặn bởi băng thông (hướng dẫn hiệu năng của NVIDIA trình bày khái niệm này), trên mức đó bị chặn bởi tính toán. Survey về "roofline" áp dụng khung này để phân tích các phương pháp suy luận LLM.

**Decode batch `B`.** Trọng số đọc một lần cho cả batch, tính toán tăng tuyến tính theo `B`. Thời gian một bước ≈ `max(t_đọc, B·t_tính_một_token)`; điểm hòa vốn là `B* = t_đọc / t_tính`.

**Prefill khác decode.** Prefill xử lý nhiều token cùng lúc nên tính toán lớn và thường bị chặn bởi tính toán; decode batch nhỏ bị chặn bởi băng thông. Paper "Efficiently Scaling Transformer Inference" xây một mô hình phân tích cho hiệu quả suy luận để chọn cách phân vùng, phản ánh chính cách nghĩ này.

```mermaid
flowchart LR
  subgraph Mỗi bước decode
    W[Đọc trọng số\nN × byte/tham số] --> C[Tính 2N FLOP\ncho mỗi token trong batch]
    KV[Đọc KV cache] --> C
  end
  C --> T{Thời gian bước}
  T -->|batch nhỏ: đọc lâu hơn tính| BW[Bị chặn bởi băng thông]
  T -->|batch lớn: tính lâu hơn đọc| CP[Bị chặn bởi tính toán]
```

## Ví dụ chạy được

Thuần Python (CPU). Thông số phần cứng là **giả định để minh họa** (300 GB/s, 20 TFLOP/s); hãy thay bằng thông số GPU của bạn:

```python
BANDWIDTH_GBPS = 300  # băng thông bộ nhớ (GB/s), giả định
PEAK_TFLOPS = 20  # đỉnh tính toán dùng được (TFLOP/s), giả định


def decode_limits(params_billion, bits_per_weight):
    weight_bytes = params_billion * 1e9 * bits_per_weight / 8
    t_memory = weight_bytes / (BANDWIDTH_GBPS * 1e9)  # thời gian đọc toàn bộ trọng số 1 lần
    flops_per_token = 2 * params_billion * 1e9  # ~2 FLOP mỗi tham số mỗi token
    t_compute = flops_per_token / (PEAK_TFLOPS * 1e12)
    return weight_bytes / 1e9, 1 / t_memory, t_memory / t_compute


print(f"{'cấu hình':<14}{'trọng số':>10}{'tối đa tok/s':>14}{'batch hòa vốn':>15}")
for name, p, bits in (("8B fp16", 8, 16), ("8B 4-bit", 8, 4.125), ("1.5B fp16", 1.5, 16)):
    gb, tps, breakeven = decode_limits(p, bits)
    print(f"{name:<14}{gb:>8.1f}GB{tps:>14.1f}{breakeven:>15.0f}")
```

Kết quả khi chạy (2026-12-01):

```
cấu hình        trọng số  tối đa tok/s  batch hòa vốn
8B fp16           16.0GB          18.8             67
8B 4-bit           4.1GB          72.7             17
1.5B fp16          3.0GB         100.0             67
```

Đọc kết quả: ở batch 1, trần tốc độ là `băng thông / byte trọng số`: 4-bit nhanh hơn fp16 khoảng 3,9 lần vì đọc ít byte hơn khoảng 3,9 lần (không phải vì tính toán nhanh hơn). Batch hòa vốn của mô hình 8B fp16 là 67: dưới mức đó thêm yêu cầu gần như miễn phí. Đây là trần lý thuyết bỏ qua KV cache, kernel kém hiệu quả và overhead; số đo thật thấp hơn, nhưng thứ tự và tỉ lệ thường đúng.

## Trong production

- **Ước lượng nhanh trước khi đo**: `tok/s tối đa ≈ băng thông / byte trọng số` ở batch 1. Nếu số đo thật thấp hơn nhiều, tìm kernel hoặc overhead.
- **Chọn GPU theo băng thông** cho suy luận độ trễ thấp, theo FLOP/s cho prefill nặng và batch lớn.
- **Batch động ([continuous batching](/glossary/continuous-batching))** là cách tận dụng "đọc trọng số miễn phí" ở thực tế; xem bài về batching.
- **Lượng tử hóa trọng số** giảm byte phải đọc nên cải thiện decode; xem bài lượng tử hóa.
- **Ngữ cảnh dài**: KV cache thêm byte phải đọc cho mỗi token, nên tốc độ giảm khi ngữ cảnh dài ra.

## Lỗi hay gặp

1. **So GPU chỉ bằng TFLOPs** cho tác vụ decode.
2. **Kỳ vọng batch lớn không ảnh hưởng độ trễ**; vượt batch hòa vốn thì độ trễ mỗi token tăng.
3. **Quên KV cache** trong ước lượng byte đọc ở ngữ cảnh dài.
4. **Dùng số FLOP của prefill để dự báo decode.**
5. **Nhầm trần lý thuyết với kết quả đo**; luôn đo trên tải thật.

## Câu hỏi phỏng vấn thường gặp

1. **Vì sao decode LLM bị chặn bởi băng thông?** Gợi ý: mỗi token đọc gần như toàn bộ trọng số, chỉ tính 2 FLOP mỗi tham số; cường độ số học thấp.
2. **Ước lượng tốc độ tối đa của mô hình X trên GPU Y ở batch 1.** Gợi ý: băng thông chia kích thước trọng số (cộng KV).
3. **Batch size ảnh hưởng thế nào?** Gợi ý: đọc trọng số chia đều cho batch nên thông lượng tăng; đến khi bị chặn bởi tính toán thì độ trễ tăng.
