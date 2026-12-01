---
title: "Lượng tử hóa sau huấn luyện: từ absmax đến GPTQ và AWQ"
track: inference-optimization
order: 2
level: intermediate
prerequisites: []
est_minutes: 10
tags: [quantization, inference, gptq, awq, memory, llm]
sources:
  - title: "Hugging Face Transformers: Quantization overview"
    url: "https://huggingface.co/docs/transformers/main/en/quantization/overview"
    kind: official
    note: "So sánh các phương pháp và phần cứng được hỗ trợ; xem trước khi chọn công cụ."
  - title: "bitsandbytes documentation"
    url: "https://huggingface.co/docs/bitsandbytes/main/en/index"
    kind: official
  - title: "CMPQ: Compensatory Quantization via Input-Aware Hessian Damping"
    url: "https://arxiv.org/abs/2611.39190"
    kind: paper
    published: 2026-11-29
    note: "Preprint mới, chưa bình duyệt. Theo abstract: nhắm vào bước hiệu chỉnh của các solver kiểu GPTQ."
  - title: "AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration"
    url: "https://arxiv.org/abs/2306.00978"
    kind: paper
    published: 2023-06-01
  - title: "QLoRA: Efficient Finetuning of Quantized LLMs"
    url: "https://arxiv.org/abs/2305.14314"
    kind: paper
    published: 2023-05-23
  - title: "SmoothQuant: Accurate and Efficient Post-Training Quantization for Large Language Models"
    url: "https://arxiv.org/abs/2211.10438"
    kind: paper
    published: 2022-11-18
  - title: "GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers"
    url: "https://arxiv.org/abs/2210.17323"
    kind: paper
    published: 2022-10-31
  - title: "LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale"
    url: "https://arxiv.org/abs/2208.07339"
    kind: paper
    published: 2022-08-15
quiz:
  - q: "Một ma trận trọng số có vài phần tử lớn gấp hàng chục lần phần còn lại. Dùng MỘT scale absmax cho cả ma trận ở int4 thì điều gì xảy ra với các trọng số bình thường?"
    options:
      - "Chúng gần như không đổi vì int4 đủ chính xác"
      - "Chúng bị làm tròn về vài mức rất thô, sai số tăng mạnh"
      - "Các outlier bị cắt về 0 còn phần còn lại giữ nguyên"
      - "Scale tự thu nhỏ theo phần tử nhỏ nhất"
    answer: 1
    explain: "Scale = max|x| / qmax bị outlier kéo lên, nên bước lượng tử rất lớn so với phần lớn trọng số nhỏ; chúng rơi vào vài mức gần 0. Chia nhóm (mỗi nhóm một scale) khoanh outlier vào nhóm của nó."
  - q: "Vì sao lượng tử hóa chỉ-trọng-số (ví dụ W4A16) thường tăng tốc giai đoạn decode của LLM rõ hơn giai đoạn prefill?"
    options:
      - "Decode dùng nhiều phép nhân ma trận lớn hơn prefill"
      - "Decode bị giới hạn bởi băng thông bộ nhớ khi đọc trọng số, nên đọc ít byte hơn là nhanh hơn"
      - "Prefill không dùng trọng số"
      - "Int4 không hỗ trợ ma trận lớn"
    answer: 1
    explain: "Mỗi token sinh ra phải đọc gần như toàn bộ trọng số từ bộ nhớ; với batch nhỏ phép tính ít nên bị chặn bởi băng thông. Prefill xử lý nhiều token cùng lúc nên bị chặn bởi tính toán, và còn phải giải lượng tử trước khi nhân."
  - q: "AWQ khác lượng tử hóa làm tròn ngây thơ ở điểm nào?"
    options:
      - "Huấn luyện lại toàn bộ mô hình bằng backprop"
      - "Dùng thống kê kích hoạt để xác định kênh trọng số quan trọng và co giãn chúng trước khi lượng tử"
      - "Giữ 50% trọng số ở fp16"
      - "Chỉ lượng tử lớp embedding"
    answer: 1
    explain: "AWQ dựa vào kích hoạt (không phải chỉ trọng số) để tìm các kênh quan trọng và áp scale theo kênh để bảo vệ chúng, không cần backprop. Theo paper chỉ khoảng 1% trọng số 'đáng giá' được bảo vệ theo cách này."
status: draft
last_verified: null
---

## Vì sao cần biết

Bạn có GPU 8 GB VRAM. Một mô hình 7B ở fp16 cần khoảng 14 GB chỉ cho trọng số, chưa kể [KV cache](/glossary/kv-cache), nên không chạy nổi. Cùng mô hình đó ở 4 bit chiếm chừng 3,6 GB và chạy được, đổi lại một chút chất lượng. [Lượng tử hóa](/glossary/quantization) là lý do phần lớn mô hình mở chạy được trên máy cá nhân, và cũng là công cụ giảm chi phí phục vụ ở production. Biết nó hoạt động thế nào giúp bạn chọn đúng định dạng thay vì thử bừa, và hiểu vì sao có bản "nhỏ mà ngu đi" và bản "nhỏ mà gần như không đổi".

## Trực giác

Lượng tử hóa là **làm tròn có chủ đích**: thay mỗi số thực 16 bit bằng một số nguyên nhỏ (4 hoặc 8 bit) kèm một "thước đo" (scale) để quy đổi ngược. Giống như ghi chiều cao mọi người theo bậc 10 cm thay vì mm: tiết kiệm chỗ, nhưng mất chi tiết.

Điểm khó nằm ở **thước đo**. Nếu một nhóm số có một giá trị khổng lồ, thước phải dài để chứa nó, và mọi giá trị nhỏ còn lại bị dồn vào vài vạch gần 0. Mọi phương pháp hiện đại (chia nhóm, GPTQ, AWQ, SmoothQuant) thực chất là các cách khác nhau để **đừng để vài giá trị lớn làm hỏng thước**.

## Cơ chế chi tiết

**Lượng tử đối xứng theo absmax.** Với `b` bit, `qmax = 2^(b-1) − 1` (int8: 127, int4: 7):

```
s   = max|x| / qmax
q   = clip(round(x / s), −qmax−1, qmax)
x̂  = q · s
```

Sai số mỗi phần tử tối đa khoảng `s/2`. Vì `s` tỉ lệ với `max|x|`, **một outlier làm tăng sai số của cả nhóm**.

**Độ chi tiết của scale.** Một scale cho cả ma trận (per-tensor) thô nhất; mỗi hàng/kênh một scale (per-channel) tốt hơn; mỗi nhóm cố định, thường 64 hoặc 128 phần tử, một scale (group-wise) là lựa chọn phổ biến cho 4 bit. Phí tổn: với nhóm 128 và scale fp16, mỗi trọng số tốn thêm `16/128 = 0,125` bit.

**Outlier trong LLM.** LLM.int8() quan sát các "đặc trưng nổi trội" mang tính hệ thống trong mô hình lớn: một số ít chiều của *kích hoạt* có độ lớn vượt trội và chi phối chất lượng. Paper tách các chiều đó ra nhân bằng độ chính xác cao, phần còn lại lượng tử int8. SmoothQuant xử lý theo hướng khác: chuyển một phần độ khó từ kích hoạt sang trọng số bằng phép co giãn theo kênh tương đương về toán học, để cả hai cùng lượng tử được ở int8.

**GPTQ** lượng tử từng lớp một lần (one-shot), dùng thông tin bậc hai (Hessian xấp xỉ từ dữ liệu hiệu chỉnh) để mỗi khi làm tròn một trọng số thì **bù sai số vào các trọng số chưa làm tròn**. Theo abstract, GPTQ lượng tử được mô hình 175 tỉ tham số trong khoảng bốn giờ GPU, xuống 3-4 bit mỗi trọng số.

**AWQ** (activation-aware) dựa trên quan sát rằng không phải trọng số nào cũng quan trọng như nhau; độ quan trọng được xác định bằng **độ lớn kích hoạt**, không phải độ lớn trọng số. AWQ co giãn các kênh quan trọng theo kênh trước khi lượng tử để giảm sai số của chúng, mà không cần huấn luyện lại hay tái tạo bằng backprop, và vẫn giữ toàn bộ trọng số ở cùng độ rộng bit (không phải mixed-precision).

```mermaid
flowchart LR
  W[Trọng số fp16] --> C[Dữ liệu hiệu chỉnh\nvài trăm mẫu]
  C --> M{Phương pháp}
  M -->|làm tròn ngây thơ| R[RTN: absmax theo nhóm]
  M -->|bù sai số bậc hai| G[GPTQ]
  M -->|co giãn kênh quan trọng| A[AWQ]
  R --> Q[Trọng số int4 + scale]
  G --> Q
  A --> Q
  Q --> D[Kernel giải lượng tử\nkhi nhân ma trận]
```

**Vì sao nhanh hơn?** Khi sinh từng token với batch nhỏ, mỗi bước phải đọc gần như toàn bộ trọng số từ bộ nhớ GPU; thời gian chủ yếu là **băng thông bộ nhớ**, không phải phép tính. Đọc 4 bit thay vì 16 bit là ít byte hơn khoảng 4 lần, nên decode nhanh hơn dù có thêm chi phí giải lượng tử. Prefill (nhiều token cùng lúc) bị chặn bởi tính toán nên lợi ích nhỏ hơn.

## Ví dụ chạy được

Chạy được trên CPU, chỉ cần numpy (`pip install numpy`). Đoạn mã so sánh một scale cho cả ma trận với scale theo nhóm 128, trên ma trận có 0,1% phần tử là outlier lớn gấp 40 lần:

```python
import numpy as np

rng = np.random.default_rng(0)
w = rng.normal(0, 0.02, size=(4096, 4096)).astype(np.float32)
w[rng.random(w.shape) < 0.001] *= 40  # outlier


def quant_dequant(x, bits, group):
    qmax = 2 ** (bits - 1) - 1
    if group is None:  # một scale cho cả ma trận
        s = np.abs(x).max() / qmax
        return np.clip(np.round(x / s), -qmax - 1, qmax) * s
    g = x.reshape(x.shape[0], -1, group)  # mỗi nhóm `group` phần tử một scale
    s = np.abs(g).max(axis=2, keepdims=True) / qmax
    s = np.where(s == 0, 1, s)
    return (np.clip(np.round(g / s), -qmax - 1, qmax) * s).reshape(x.shape)


for bits in (8, 4):
    for name, grp in (("per-tensor", None), ("group 128", 128)):
        e = quant_dequant(w, bits, grp) - w
        print(f"int{bits} {name:<10} MSE={np.mean(e**2):.3e}")
```

Kết quả khi chạy với seed trên (ghi ngày 2026-12-01):

```
int8 per-tensor  MSE=5.011e-05
int8 group 128   MSE=4.261e-07
int4 per-tensor  MSE=4.159e-04
int4 group 128   MSE=3.663e-05
```

Chia nhóm giảm sai số bình phương khoảng 100 lần ở int8 và khoảng 11 lần ở int4 trong thí nghiệm này. Đây là dữ liệu tổng hợp, không phải kết quả trên mô hình thật; nó chỉ minh họa cơ chế "outlier phá thước".

Để chạy mô hình thật trên 8 GB VRAM, hai đường phổ biến: tải bản GGUF 4 bit (ví dụ `Q4_K_M`) cho llama.cpp, hoặc dùng bitsandbytes (`load_in_4bit`) trong Transformers. Xem tài liệu ở mục Đọc thêm để biết cờ và phiên bản hiện hành, vì API thay đổi theo bản phát hành.

## Trong production

- **Chọn theo mục tiêu**: giảm bộ nhớ để vừa GPU (weight-only 4 bit) khác với tăng thông lượng ở batch lớn (W8A8 dùng lõi int8, hoặc [FP8](/glossary/fp8) trên GPU hỗ trợ). Đo trên tải thật của bạn.
- **Dữ liệu hiệu chỉnh** quyết định chất lượng của GPTQ/AWQ. Dùng mẫu giống phân phối truy vấn thật, không dùng văn bản chung chung.
- **Chất lượng không đo bằng perplexity một mình.** Chạy bộ đánh giá nhiệm vụ của bạn trước và sau; suy giảm hay dồn vào nhiệm vụ khó như suy luận nhiều bước, mã, ngôn ngữ ít tài nguyên (bao gồm tiếng Việt).
- **Đánh đổi**: 8 bit thường gần như không mất chất lượng; 4 bit cần kiểm tra; dưới 4 bit cần nghiên cứu kỹ. KV cache cũng có thể lượng tử, nhưng là bài toán riêng.
- **Chi phí ẩn**: kernel giải lượng tử phải có sẵn cho phần cứng và framework của bạn; định dạng không hỗ trợ sẽ chạy chậm hơn dù nhỏ hơn.

## Lỗi hay gặp

1. **Chỉ nhìn kích thước file**, không đo chất lượng và tốc độ trên đúng phần cứng.
2. **Hiệu chỉnh bằng dữ liệu lệch miền** rồi ngạc nhiên khi mô hình kém trên miền thật.
3. **Lẫn weight-only với W8A8**: bản weight-only không dùng lõi int8 nên không "nhanh gấp đôi" ở mọi cỡ batch.
4. **Quên rằng KV cache vẫn ở fp16** và có thể lớn hơn phần trọng số tiết kiệm được ở ngữ cảnh dài.
5. **Dùng bản lượng tử của người lạ** mà không kiểm tra nguồn và không chạy đánh giá; file mô hình là mã thực thi tiềm tàng nếu dùng định dạng không an toàn.

## Câu hỏi phỏng vấn thường gặp

1. **Vì sao outlier làm lượng tử hóa khó và người ta giải quyết thế nào?** Gợi ý: scale theo max nên outlier làm thô mọi giá trị còn lại. Giải pháp: scale theo nhóm/kênh, tách outlier (LLM.int8), chuyển độ khó sang trọng số (SmoothQuant), co giãn kênh quan trọng (AWQ), bù sai số (GPTQ).
2. **Lượng tử weight-only 4 bit có làm decode nhanh hơn không, và khi nào không?** Gợi ý: nhanh khi bị chặn bởi băng thông (batch nhỏ). Lợi ích giảm khi batch lớn hoặc prefill, vì lúc đó bị chặn bởi tính toán và còn chi phí giải lượng tử.
3. **GPTQ và AWQ khác nhau thế nào?** Gợi ý: GPTQ dùng Hessian bậc hai để bù sai số từng lớp; AWQ dùng thống kê kích hoạt để co giãn kênh quan trọng; cả hai là PTQ dùng ít dữ liệu hiệu chỉnh.
