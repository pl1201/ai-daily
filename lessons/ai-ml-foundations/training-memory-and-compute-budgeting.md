---
title: "Dự toán bộ nhớ và tính toán khi huấn luyện: 16 byte mỗi tham số và 6ND"
track: ai-ml-foundations
order: 4
level: intermediate
prerequisites: [ai-ml-foundations/mixed-precision-and-numerics]
est_minutes: 9
tags: [training, memory, compute, scaling-laws, adam, chinchilla, zero]
sources:
  - title: "Hugging Face Transformers: Efficient training on a single GPU"
    url: "https://huggingface.co/docs/transformers/main/en/perf_train_gpu_one"
    kind: official
    note: "Danh sách kỹ thuật tiết kiệm bộ nhớ: gradient checkpointing, accumulation, mixed precision, optimizer 8-bit."
  - title: "Scaling Laws for LLM Memory Sparsity"
    url: "https://arxiv.org/abs/2611.37471"
    kind: paper
    published: 2026-11-27
    note: "Preprint mới, chưa bình duyệt. Theo abstract: quy luật scaling cho kiến trúc bộ nhớ thưa, so với Transformer dày và MoE."
  - title: "Training Compute-Optimal Large Language Models"
    url: "https://arxiv.org/abs/2203.15556"
    kind: paper
    published: 2022-03-29
  - title: "Scaling Laws for Neural Language Models"
    url: "https://arxiv.org/abs/2001.08361"
    kind: paper
    published: 2020-01-23
  - title: "ZeRO: Memory Optimizations Toward Training Trillion Parameter Models"
    url: "https://arxiv.org/abs/1910.02054"
    kind: paper
    published: 2019-10-04
quiz:
  - q: "Huấn luyện đầy đủ bằng Adam với độ chính xác hỗn hợp (trọng số fp16, gradient fp16, bản master fp32, hai moment fp32) cần bao nhiêu byte mỗi tham số cho trạng thái mô hình (chưa tính activation)?"
    options:
      - "4 byte"
      - "8 byte"
      - "16 byte"
      - "32 byte"
    answer: 2
    explain: "2 (trọng số fp16) + 2 (gradient fp16) + 4 (master fp32) + 4 (m) + 4 (v) = 16 byte. Mô hình 8 tỉ tham số cần khoảng 128 GB chỉ cho trạng thái này."
  - q: "FLOP huấn luyện xấp xỉ bao nhiêu cho mô hình N tham số trên D token (bỏ qua attention)?"
    options:
      - "N + D"
      - "2·N·D"
      - "6·N·D"
      - "N·D²"
    answer: 2
    explain: "Forward ~2N FLOP mỗi token, backward gấp khoảng hai lần forward (~4N), tổng ~6N mỗi token, nhân D token ra 6ND."
  - q: "Kết luận chính của Chinchilla về phân bổ ngân sách tính toán cố định là gì?"
    options:
      - "Chỉ nên tăng kích thước mô hình"
      - "Cần tăng cân bằng cả số tham số và số token huấn luyện: mỗi lần gấp đôi mô hình thì cũng gấp đôi số token"
      - "Chỉ nên tăng dữ liệu"
      - "Dữ liệu không quan trọng"
    answer: 1
    explain: "Abstract: các LLM hiện hành bị huấn luyện thiếu dữ liệu; để tối ưu tính toán, kích thước mô hình và số token nên được tăng đều nhau."
status: draft
last_verified: null
---

## Vì sao cần biết

Trước khi thuê GPU hay bấm chạy một job huấn luyện, bạn cần biết nó có vừa bộ nhớ không và mất bao lâu. Hai phép tính nhẩm đủ để loại 90% kế hoạch bất khả thi: **bộ nhớ trạng thái ≈ 16 byte × số tham số** (huấn luyện đầy đủ) và **FLOP ≈ 6 × N × D**. Với máy 8 GB VRAM, hai con số này giải thích vì sao bạn fine-tune bằng [LoRA](/glossary/lora)/QLoRA chứ không huấn luyện đầy đủ, và vì sao tiền huấn luyện từ đầu không khả thi trên máy cá nhân.

## Trực giác

Huấn luyện không chỉ giữ trọng số: với mỗi tham số, bạn còn giữ gradient, bản sao chính xác cao và hai "ký ức" của bộ tối ưu Adam. Mỗi tham số thành một "gia đình" 16 byte. Về thời gian: mỗi token phải đi qua mô hình (đi) và quay lại tính gradient (về, gấp đôi công); số "chuyến" bằng số token.

## Cơ chế chi tiết

**Bộ nhớ trạng thái mô hình** với Adam và độ chính xác hỗn hợp (xem bài trước), mỗi tham số:

```
trọng số fp16 (2) + gradient fp16 (2) + bản master fp32 (4) + Adam m fp32 (4) + Adam v fp32 (4) = 16 byte
```

Chưa tính **activation** (tỉ lệ với batch × độ dài × số lớp; giảm bằng [gradient checkpointing](/glossary/gradient-checkpointing), đổi bộ nhớ lấy thời gian tính lại) và bộ nhớ đệm tạm. Paper ZeRO phân tích chính các dư thừa bộ nhớ này trong huấn luyện song song dữ liệu và loại bỏ chúng bằng cách chia nhỏ trạng thái giữa các thiết bị.

**Tính toán.** Forward ≈ `2N` FLOP mỗi token, backward ≈ `2×` forward, tổng ≈ `6N` mỗi token; với `D` token: `C ≈ 6·N·D` (bỏ qua phần attention theo độ dài ngữ cảnh). Đây là xấp xỉ của bài này để ước lượng nhanh, không phải kết quả đo.

**[Scaling laws](/glossary/scaling-laws).** Kaplan et al.: loss tuân theo luật lũy thừa theo kích thước mô hình, dữ liệu và tính toán, trên hơn bảy bậc độ lớn; kiến trúc chi tiết như chiều rộng/sâu ít ảnh hưởng trong khoảng rộng. Hoffmann et al. (Chinchilla): huấn luyện hơn 400 mô hình, kết luận với ngân sách tính toán cố định, kích thước mô hình và số token nên **tăng đều nhau**; các LLM thời đó bị huấn luyện thiếu dữ liệu. Chinchilla (70B) dùng cùng ngân sách với Gopher nhưng 4 lần dữ liệu. Quy tắc ngón tay cái phổ biến suy ra từ đây là khoảng 20 token mỗi tham số (Chinchilla 70B trên khoảng 1,4 nghìn tỉ token); đối chiếu bảng trong paper trước khi dùng như hằng số. Lưu ý quy luật "tối ưu tính toán" không xét chi phí suy luận: mô hình nhỏ huấn luyện nhiều dữ liệu hơn mức tối ưu có thể rẻ hơn khi phục vụ.

```mermaid
flowchart LR
  P[N tham số] --> M[Bộ nhớ trạng thái\n16 byte × N]
  P --> C[FLOP ≈ 6·N·D]
  D[D token] --> C
  A[Activation\nbatch × độ dài × lớp] --> T[Tổng VRAM]
  M --> T
  C --> TM[Thời gian =\nFLOP / FLOP/s duy trì]
```

## Ví dụ chạy được

Thuần Python (CPU): bộ nhớ trạng thái của huấn luyện đầy đủ so với [QLoRA](/glossary/qlora) (ước lượng thô), và thời gian tiền huấn luyện mô hình 1,5B theo quy tắc 20 token/tham số trên một GPU nhỏ. Kích thước ẩn/số lớp chỉ mang tính minh họa:

```python
def full_finetune_gb(params_b):
    n = params_b * 1e9
    per_param = 2 + 2 + 4 + 4 + 4  # trọng số fp16 + gradient fp16 + bản fp32 + Adam m + Adam v
    return n * per_param / 1e9, per_param


def lora_qlora_gb(params_b, r=16, hidden=4096, layers=32, targets_per_layer=4):
    """Ước lượng thô: trọng số gốc đóng băng (4-bit) + adapter LoRA có gradient và Adam."""
    base = params_b * 1e9 * (4 + 16 / 64) / 8  # NF4 + scale mỗi 64 phần tử (xấp xỉ)
    lora_params = layers * targets_per_layer * r * (hidden + hidden)
    adapters = lora_params * (2 + 2 + 4 + 4 + 4)
    return (base + adapters) / 1e9, lora_params


# (tên, số tham số tỉ, số chiều ẩn, số lớp)
for name, p, hidden, layers in (("1.5B", 1.5, 2048, 24), ("8B", 8, 4096, 32)):
    full, bytes_pp = full_finetune_gb(p)
    q, lora_p = lora_qlora_gb(p, hidden=hidden, layers=layers)
    print(
        f"{name}: huấn luyện đầy đủ ~{full:6.1f} GB ({bytes_pp} byte/tham số) | QLoRA r=16 ~{q:5.1f} GB ({lora_p / 1e6:.1f}M tham số huấn luyện)"
    )

N, D = 1.5e9, 20 * 1.5e9  # ngón tay cái: ~20 token mỗi tham số
C = 6 * N * D  # FLOP huấn luyện xấp xỉ 6 N D
sustained = 8e12  # 8 TFLOP/s duy trì được (giả định cho một GPU nhỏ)
print(
    f"tiền huấn luyện 1.5B trên 30B token: {C:.2e} FLOP -> {C / sustained / 86400:.0f} ngày ở 8 TFLOP/s"
)
```

Kết quả khi chạy (2026-12-01):

```
1.5B: huấn luyện đầy đủ ~  24.0 GB (16 byte/tham số) | QLoRA r=16 ~  0.9 GB (6.3M tham số huấn luyện)
8B: huấn luyện đầy đủ ~ 128.0 GB (16 byte/tham số) | QLoRA r=16 ~  4.5 GB (16.8M tham số huấn luyện)
tiền huấn luyện 1.5B trên 30B token: 2.70e+20 FLOP -> 391 ngày ở 8 TFLOP/s
```

Đọc kết quả: ngay cả mô hình 1,5B cũng cần ~24 GB trạng thái nếu huấn luyện đầy đủ, vượt xa 8 GB; QLoRA đưa mô hình 8B về cỡ 4,5 GB (chưa tính activation, nên thực tế cần thêm). Tiền huấn luyện từ đầu 1,5B mất cỡ một năm trên một GPU nhỏ ở giả định này: lý do kinh tế khiến hầu hết dự án fine-tune từ checkpoint có sẵn. Hãy thay 8 TFLOP/s bằng số đo thật của máy bạn.

## Trong production

- **Dự toán trước, đo sau**: tính bộ nhớ và thời gian; chạy thử vài bước để lấy FLOP/s duy trì thực tế (thường thấp hơn đỉnh nhiều).
- **Đòn bẩy bộ nhớ** (xem tài liệu HF): gradient checkpointing, tích lũy gradient (batch lớn ảo), mixed precision, optimizer 8-bit, chia trạng thái (ZeRO/FSDP) khi có nhiều GPU.
- **Chọn kích thước mô hình theo ngân sách**: với ngân sách cố định, quy luật Chinchilla gợi ý cân bằng N và D; nếu phục vụ nhiều, cân nhắc mô hình nhỏ hơn huấn luyện nhiều dữ liệu hơn.
- **Ghi chi phí**: GPU-giờ, FLOP, token; dùng làm đường cơ sở khi so các lần chạy.
- **Cảnh giác ngoại suy**: quy luật scaling là thực nghiệm trên các họ mô hình đã xét; kiến trúc khác (ví dụ bộ nhớ thưa, MoE) có luật riêng, đúng như preprint trong Đọc thêm nghiên cứu.

## Lỗi hay gặp

1. **Chỉ tính trọng số** (2 byte/tham số) và quên gradient, optimizer, activation.
2. **Đặt batch theo độ dài tối đa** làm activation bùng nổ.
3. **Dùng 6ND cho suy luận** (chi phí suy luận khác: ~2N mỗi token và bị chặn bởi băng thông).
4. **Tin FLOP/s đỉnh** thay vì FLOP/s duy trì được.
5. **Xem "20 token/tham số" là định luật bất biến** thay vì quy tắc xấp xỉ cho một họ mô hình và mục tiêu cụ thể.

## Câu hỏi phỏng vấn thường gặp

1. **Fine-tune đầy đủ mô hình 7B cần bao nhiêu bộ nhớ?** Gợi ý: 16 byte × 7B ≈ 112 GB cho trạng thái, cộng activation; vì vậy dùng LoRA/QLoRA hoặc chia trạng thái nhiều GPU.
2. **Vì sao 6ND?** Gợi ý: forward 2N, backward 4N mỗi token; bỏ qua attention.
3. **Chinchilla nói gì và hạn chế của nó?** Gợi ý: cân bằng N và D cho ngân sách tính toán cố định; không xét chi phí suy luận, phụ thuộc họ mô hình.
