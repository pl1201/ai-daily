---
title: "Độ chính xác số: fp32, fp16, bf16, FP8 và loss scaling"
track: ai-ml-foundations
order: 3
level: intermediate
prerequisites: []
est_minutes: 9
tags: [mixed-precision, fp16, bf16, fp8, numerics, training, loss-scaling]
sources:
  - title: "PyTorch: Automatic Mixed Precision package (torch.amp)"
    url: "https://docs.pytorch.org/docs/stable/amp.html"
    kind: official
  - title: "FP8 Formats for Deep Learning"
    url: "https://arxiv.org/abs/2209.05433"
    kind: paper
    published: 2022-09-12
  - title: "Mixed Precision Training"
    url: "https://arxiv.org/abs/1710.03740"
    kind: paper
    published: 2017-10-10
quiz:
  - q: "Điểm khác chính giữa fp16 và bf16 là gì?"
    options:
      - "bf16 dùng nhiều bit hơn fp16"
      - "bf16 giữ 8 bit mũ như fp32 (phạm vi rộng) nhưng ít bit định trị hơn (kém chính xác hơn), còn fp16 có phạm vi hẹp (lớn nhất khoảng 65.504) nhưng chính xác hơn"
      - "fp16 rộng hơn bf16"
      - "Không có khác biệt"
    answer: 1
    explain: "Trong thí nghiệm của bài: 70000 tràn thành inf ở fp16 nhưng biểu diễn được ở bf16 (xấp xỉ 70144), trong khi sai số tương đối trung bình của bf16 khoảng 8 lần lớn hơn fp16."
  - q: "Vì sao huấn luyện fp16 cần loss scaling?"
    options:
      - "Để tăng tốc độ học"
      - "Để gradient rất nhỏ không bị làm tròn về 0 (underflow) trong fp16; nhân loss lên một hệ số rồi chia lại gradient trước khi cập nhật"
      - "Để giảm số lớp"
      - "Để tránh overfitting"
    answer: 1
    explain: "Gradient 2e-8 trở thành 0 ở fp16, nhưng sau khi nhân 1024 thì biểu diễn được (khoảng 2,05e-5), rồi chia lại 1024 ra gần đúng 2e-8."
  - q: "Trong huấn luyện độ chính xác hỗn hợp theo Micikevicius et al., vì sao nên giữ một bản sao trọng số fp32?"
    options:
      - "Để dễ lưu checkpoint"
      - "Để tích lũy các cập nhật nhỏ của gradient mà không bị mất do độ chính xác thấp"
      - "Để tăng kích thước batch"
      - "Để tránh dùng GPU"
    answer: 1
    explain: "Abstract khuyến nghị duy trì một bản sao fp32 của trọng số để tích lũy gradient sau mỗi bước tối ưu; cập nhật nhỏ cộng vào trọng số lớn sẽ mất ở độ chính xác thấp."
status: draft
last_verified: null
---

## Vì sao cần biết

Chọn kiểu dữ liệu số quyết định bộ nhớ, tốc độ và độ ổn định của cả huấn luyện lẫn suy luận. Những lỗi như loss thành `NaN`, mô hình không học, hay kết quả khác nhau giữa các máy thường bắt nguồn từ tràn số, mất độ chính xác hoặc gradient biến mất ở độ chính xác thấp. Hiểu vài định dạng cơ bản giúp bạn chẩn đoán nhanh và chọn đúng giữa fp16, [bf16](/glossary/bf16), [FP8](/glossary/fp8).

## Trực giác

Số dấu phẩy động có hai "núm vặn": **phạm vi** (bao nhiêu bit cho số mũ) và **độ mịn** (bao nhiêu bit cho phần định trị). fp16 mịn hơn nhưng phạm vi hẹp; bf16 phạm vi rộng như fp32 nhưng thô hơn. Giống chọn thước: thước ngắn khắc mm (fp16) không đo được căn phòng, thước dài khắc cm (bf16) đo được cả sân nhưng không đo được độ dày tờ giấy.

## Cơ chế chi tiết

| Định dạng | Bit mũ | Bit định trị | Đặc điểm |
| --- | --- | --- | --- |
| fp32 | 8 | 23 | chuẩn tham chiếu |
| fp16 | 5 | 10 | lớn nhất ~65.504; dễ tràn/underflow nên thường cần loss scaling |
| bf16 | 8 | 7 | phạm vi như fp32; thô hơn fp16; thường không cần loss scaling |
| FP8 (E4M3, E5M2) | 4 hoặc 5 | 3 hoặc 2 | paper đề xuất hai mã hóa; cho kết quả khớp huấn luyện 16 bit trên nhiều tác vụ |

**Huấn luyện độ chính xác hỗn hợp** (Micikevicius et al.): lưu trọng số, kích hoạt, gradient ở nửa độ chính xác; hai kỹ thuật bù mất mát: (1) giữ bản sao trọng số fp32 để tích lũy cập nhật; (2) **[loss scaling](/glossary/loss-scaling)** để gradient nhỏ không biến mất. PyTorch cung cấp `torch.amp` (autocast chọn kiểu từng phép toán và `GradScaler` cho fp16).

**FP8.** Paper đề xuất định dạng E4M3 (mũ 4 bit, định trị 3 bit) và E5M2, cho kết quả khớp huấn luyện 16 bit trên nhiều kiến trúc ảnh và ngôn ngữ; E4M3 mở rộng phạm vi bằng cách bỏ biểu diễn vô cực. FP8 cần phần cứng và thư viện hỗ trợ.

**Quy tắc thực dụng**: tích lũy (cộng dồn, norm, softmax) giữ ở độ chính xác cao hơn; nhân ma trận chạy ở độ chính xác thấp.

```mermaid
flowchart LR
  M[Trọng số master fp32] --> C[Sao sang fp16/bf16\ncho forward]
  C --> F[Forward + loss]
  F --> S[Nhân loss với hệ số\n(nếu fp16)]
  S --> B[Backward: gradient fp16]
  B --> U[Chia lại hệ số,\nkiểm tra inf/NaN]
  U -->|ổn| O[Cập nhật master fp32]
  U -->|inf/NaN| K[Bỏ bước, giảm hệ số]
  O --> M
```

## Ví dụ chạy được

Chạy trên CPU với numpy (`pip install numpy`). Bf16 được mô phỏng bằng cách lấy 16 bit đầu của số fp32 (có làm tròn):

```python
import numpy as np

# 1) Giới hạn của fp16
print(
    "fp16 lớn nhất:",
    np.finfo(np.float16).max,
    "| nhỏ nhất dương (chuẩn):",
    np.finfo(np.float16).tiny,
)
with np.errstate(over="ignore"):
    print("70000 -> fp16:", np.float16(70000))


# 2) bf16 giữ 8 bit mũ của fp32, chỉ còn 7 bit phần định trị
def to_bf16(x):
    bits = np.asarray(x, dtype=np.float32).view(np.uint32)
    return ((bits + 0x7FFF + ((bits >> 16) & 1)) & 0xFFFF0000).view(
        np.float32
    )  # làm tròn về gần nhất, chẵn


print("70000 -> bf16:", float(to_bf16(np.float32(70000))))

rng = np.random.default_rng(0)
x = rng.standard_normal(100_000).astype(np.float32)
rel = lambda y: np.mean(np.abs(y - x) / np.abs(x))
print(
    f"sai số tương đối trung bình: fp16 {rel(x.astype(np.float16).astype(np.float32)):.2e} | bf16 {rel(to_bf16(x)):.2e}"
)

# 3) Gradient nhỏ biến mất ở fp16; loss scaling cứu được
g = np.float32(2e-8)
print("gradient 2e-8 -> fp16:", np.float16(g))
scale = 1024.0
print(
    "nhân 1024 rồi fp16 :",
    np.float16(g * scale),
    "-> chia lại:",
    float(np.float16(g * scale)) / scale,
)
```

Kết quả khi chạy (2026-12-01):

```
fp16 lớn nhất: 6.55e+04 | nhỏ nhất dương (chuẩn): 6.104e-05
70000 -> fp16: inf
70000 -> bf16: 70144.0
sai số tương đối trung bình: fp16 1.76e-04 | bf16 1.41e-03
gradient 2e-8 -> fp16: 0.0
nhân 1024 rồi fp16 : 2.05e-05 -> chia lại: 2.0023435354232788e-08
```

Ba điều rút ra: fp16 tràn ở 70.000 còn bf16 thì không; bf16 kém chính xác hơn khoảng 8 lần ở đây (1,41e-3 so với 1,76e-4, phù hợp với hơn 3 bit định trị ít hơn); và gradient `2e-8` mất hoàn toàn ở fp16 nhưng được cứu bằng loss scaling. Đây là mô phỏng số học trên CPU, không đo tốc độ.

## Trong production

- **Mặc định hiện nay cho huấn luyện trên GPU đời mới**: bf16 (phạm vi rộng nên ổn định hơn, không cần `GradScaler`). Với GPU chỉ có fp16 (cũ hơn), dùng fp16 kèm loss scaling.
- **Suy luận**: fp16/bf16 cho trọng số; thấp hơn (int8, int4, FP8) cần kiểm tra chất lượng (xem bài [lượng tử hóa](/glossary/quantization)).
- **Debug `NaN`**: bật phát hiện bất thường, kiểm tra tràn ở softmax/exp, giảm learning rate, kiểm tra loss scale.
- **Tái lập**: kết quả khác nhau giữa phần cứng/kernel ở cỡ sai số số học; đừng so bằng `==`.
- **FP8**: chỉ khi phần cứng và framework hỗ trợ; đo ổn định trước khi tin.

## Lỗi hay gặp

1. **Dùng fp16 không loss scaling** rồi thấy mô hình không học.
2. **Tích lũy ở độ chính xác thấp** (cộng nhiều số nhỏ vào số lớn) làm mất thông tin.
3. **Cho rằng bf16 "chính xác như fp32"**; nó thô hơn fp16.
4. **Chuyển checkpoint giữa kiểu dữ liệu** mà không kiểm tra giá trị cực đại gây tràn.
5. **So sánh tốc độ giữa kiểu dữ liệu** khi kernel khác nhau làm nhiễu kết quả.

## Câu hỏi phỏng vấn thường gặp

1. **fp16 so với bf16?** Gợi ý: bit mũ/định trị; phạm vi vs độ mịn; loss scaling; hỗ trợ phần cứng.
2. **Loss scaling là gì, vì sao cần?** Gợi ý: gradient nhỏ underflow ở fp16; nhân loss, chia gradient, động hóa hệ số.
3. **Vì sao giữ trọng số master fp32?** Gợi ý: tích lũy cập nhật nhỏ không bị làm tròn mất.
