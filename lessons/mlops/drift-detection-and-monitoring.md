---
title: "Phát hiện drift và giám sát mô hình: đừng để báo động giả làm bạn mệt"
track: mlops
order: 3
level: intermediate
prerequisites: [evaluation-stats/confidence-intervals-for-evals]
est_minutes: 10
tags: [mlops, drift, monitoring, ks-test, psi, false-alarm]
sources:
  - title: "Evidently AI documentation"
    url: "https://docs.evidentlyai.com/"
    kind: official
    note: "Thư viện mã nguồn mở cho báo cáo drift và giám sát dữ liệu/mô hình."
  - title: "SciPy: scipy.stats.ks_2samp"
    url: "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ks_2samp.html"
    kind: official
  - title: "When Drift Detectors cry Wolf: False Alarm Rates in continuous ML Monitoring"
    url: "https://arxiv.org/abs/2607.17336"
    kind: paper
    published: 2026-07-19
    note: "Preprint, chưa bình duyệt. Theo abstract: báo động giả tích lũy khi giám sát lặp lại trên nhiều đặc trưng; PSI nhạy với cỡ batch nhỏ."
  - title: "Failing Loudly: An Empirical Study of Methods for Detecting Dataset Shift"
    url: "https://arxiv.org/abs/1810.11953"
    kind: paper
    published: 2018-10-29
quiz:
  - q: "Bạn giám sát 50 đặc trưng mỗi ngày, mỗi đặc trưng một kiểm định KS ở mức 0,05 và KHÔNG có drift thật. Xác suất có ít nhất một báo động mỗi ngày xấp xỉ bao nhiêu?"
    options:
      - "5%"
      - "Khoảng 92%"
      - "50%"
      - "0%"
    answer: 1
    explain: "1 − (1 − 0,05)^50 ≈ 92,3%. Mô phỏng trong bài cho 28/30 ngày báo động giả. Đó là lý do cần hiệu chỉnh nhiều so sánh (ví dụ Bonferroni) hoặc cộng gộp tín hiệu."
  - q: "Drift dữ liệu (covariate shift) khác concept drift ra sao?"
    options:
      - "Drift dữ liệu: phân phối đầu vào đổi; concept drift: quan hệ giữa đầu vào và nhãn đổi"
      - "Hai cái giống nhau"
      - "Drift dữ liệu chỉ ảnh hưởng nhãn"
      - "Concept drift chỉ xảy ra ở ảnh"
    answer: 0
    explain: "Phát hiện đầu vào đổi không chứng minh mô hình kém đi (có thể vô hại), còn concept drift làm mô hình sai dù đầu vào trông quen. Cần chỉ số chất lượng thật khi nhãn về."
  - q: "Theo 'Failing Loudly', cách nào hoạt động tốt nhất trong các thử nghiệm của họ?"
    options:
      - "Kiểm định hai mẫu sau khi giảm chiều bằng bộ phân loại đã huấn luyện sẵn"
      - "Chỉ nhìn độ chính xác"
      - "So sánh trung bình từng đặc trưng"
      - "Không phương pháp nào hiệu quả"
    answer: 0
    explain: "Abstract: trong các dịch chuyển họ khảo sát, cách dựa trên kiểm định hai mẫu với bộ phân loại đã huấn luyện để giảm chiều cho kết quả tốt nhất."
status: draft
last_verified: null
---

## Vì sao cần biết

Mô hình rời phòng thí nghiệm là bắt đầu già đi: người dùng đổi hành vi, nguồn dữ liệu đổi định dạng, mùa vụ đến. Nếu không giám sát, bạn chỉ biết khi khách phàn nàn. Nhưng giám sát ngây thơ lại nguy hiểm theo hướng ngược lại: hàng chục đặc trưng nhân với hàng chục ngày thành cơn mưa báo động giả, đội ngũ tắt cảnh báo, và lần [drift](/glossary/data-drift) thật bị bỏ qua. Bài này giúp bạn cân bằng hai mặt đó.

## Trực giác

Máy đo huyết áp báo động mỗi khi số hơi cao sẽ bị tắt tiếng. Máy tốt báo khi có thay đổi **đủ lớn, đủ bền và đáng quan tâm** (ảnh hưởng đến kết quả sức khỏe). Giám sát mô hình cũng vậy: phát hiện thay đổi phân phối là bước một; bước hai là hỏi "có làm mô hình tệ đi không?".

## Cơ chế chi tiết

**Loại dịch chuyển**: *covariate shift* (phân phối đầu vào đổi), *label shift* (phân phối nhãn đổi), *concept drift* (quan hệ đầu vào-nhãn đổi). Chỉ concept drift chắc chắn làm mô hình sai; hai loại kia có thể vô hại.

**Công cụ phát hiện cho một đặc trưng**
- **KS (Kolmogorov-Smirnov)**: chênh lệch lớn nhất giữa hai hàm phân phối thực nghiệm; kiểm định hai mẫu cho p-value.
- **PSI (Population Stability Index)**: so tỉ lệ rơi vào các khoảng phân vị; quy ước thực dụng thường dùng ngưỡng cỡ vài phần mười; preprint trong Đọc thêm báo cáo PSI nhạy với cỡ batch nhỏ và ổn định hơn khi batch vượt khoảng 200 mẫu.
- **Với nhiều chiều hoặc dữ liệu phi cấu trúc**: "Failing Loudly" thấy kiểm định hai mẫu sau khi giảm chiều bằng bộ phân loại đã huấn luyện sẵn cho kết quả tốt nhất trong các dịch chuyển họ thử, và phương pháp phân biệt miền (domain classifier) giúp mô tả định tính dịch chuyển có hại hay không.

**Vấn đề nhân nhiều so sánh.** Nếu có `F` đặc trưng, mỗi cái kiểm ở mức `α`, xác suất có ít nhất một báo động giả mỗi lần kiểm là `1 − (1−α)^F`. Theo dõi lặp lại theo thời gian nhân thêm. Cách xử lý: hiệu chỉnh (Bonferroni/Holm), cộng gộp theo nhóm đặc trưng, yêu cầu báo động kéo dài nhiều kỳ, ưu tiên đặc trưng quan trọng, và gắn kết với chỉ số chất lượng.

**Chất lượng thật.** Khi nhãn về chậm hoặc không có, dùng chỉ số thay thế: phân phối điểm dự đoán, độ tin cậy trung bình, tỉ lệ từ chối, phản hồi người dùng; khi nhãn về, tính chỉ số thật theo cửa sổ.

```mermaid
flowchart TD
  L[Log suy luận\nđặc trưng + dự đoán] --> W[Cửa sổ hiện tại]
  R[Tham chiếu: dữ liệu huấn luyện\nhoặc giai đoạn ổn định] --> CMP
  W --> CMP[So sánh theo đặc trưng\nKS / PSI / phân loại miền]
  CMP --> MC[Hiệu chỉnh nhiều so sánh,\nyêu cầu kéo dài]
  MC --> A{Báo động?}
  A -->|không| OK[Tiếp tục]
  A -->|có| Q[Kiểm tra chỉ số chất lượng\nnếu có nhãn]
  Q --> DEC[Quyết định:\nhuấn luyện lại / theo dõi / rollback]
```

## Ví dụ chạy được

Cài KS và PSI bằng numpy (CPU; p-value KS ở đây là xấp xỉ chuỗi Kolmogorov, dùng `scipy.stats.ks_2samp` cho hệ thật), rồi mô phỏng báo động giả: 50 đặc trưng, 30 ngày, hoàn toàn không có drift thật:

```python
import numpy as np

rng = np.random.default_rng(0)


def ks_stat(a, b):
    grid = np.sort(np.concatenate([a, b]))
    cdf = lambda x: np.searchsorted(np.sort(x), grid, side="right") / len(x)
    return float(np.max(np.abs(cdf(a) - cdf(b))))


def ks_pvalue(d, n, m):
    en = np.sqrt(n * m / (n + m))
    lam = (en + 0.12 + 0.11 / en) * d
    s = sum(2 * (-1) ** (k - 1) * np.exp(-2 * (k * lam) ** 2) for k in range(1, 101))
    return float(min(1.0, max(0.0, s)))


def psi(ref, cur, bins=10):
    edges = np.quantile(ref, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    r = np.histogram(ref, edges)[0] / len(ref) + 1e-6
    c = np.histogram(cur, edges)[0] / len(cur) + 1e-6
    return float(np.sum((c - r) * np.log(c / r)))


ref = rng.normal(0, 1, 5000)
for name, cur in (
    ("không trôi", rng.normal(0, 1, 5000)),
    ("trôi nhẹ (+0.3)", rng.normal(0.3, 1, 5000)),
    ("trôi mạnh (+1.0)", rng.normal(1.0, 1, 5000)),
):
    d = ks_stat(ref, cur)
    print(f"{name:<18} KS={d:.3f} p={ks_pvalue(d, len(ref), len(cur)):.3g} PSI={psi(ref, cur):.3f}")

F, DAYS, ALPHA, N = 50, 30, 0.05, 500
false_alarm_days = 0
for _ in range(DAYS):
    false_alarm_days += any(
        ks_pvalue(ks_stat(rng.normal(0, 1, N), rng.normal(0, 1, N)), N, N) < ALPHA for _ in range(F)
    )
print(
    f"{F} đặc trưng, alpha={ALPHA}, không có trôi thật: báo động ở {false_alarm_days}/{DAYS} ngày"
)
print(f"lý thuyết: 1 - (1-alpha)^F = {1 - (1 - ALPHA) ** F:.1%} số ngày")
bonf = 0
for _ in range(DAYS):
    bonf += any(
        ks_pvalue(ks_stat(rng.normal(0, 1, N), rng.normal(0, 1, N)), N, N) < ALPHA / F
        for _ in range(F)
    )
print(f"hiệu chỉnh Bonferroni (alpha/F): báo động ở {bonf}/{DAYS} ngày")
```

Kết quả khi chạy (2026-12-01):

```
không trôi         KS=0.026 p=0.0743 PSI=0.005
trôi nhẹ (+0.3)    KS=0.133 p=5.03e-39 PSI=0.098
trôi mạnh (+1.0)   KS=0.384 p=1.58e-322 PSI=0.943
50 đặc trưng, alpha=0.05, không có trôi thật: báo động ở 28/30 ngày
lý thuyết: 1 - (1-alpha)^F = 92.3% số ngày
hiệu chỉnh Bonferroni (alpha/F): báo động ở 3/30 ngày
```

Ba điều: PSI tăng theo độ trôi (0,005 → 0,098 → 0,943); với 5.000 mẫu mỗi bên, KS phát hiện cả trôi nhẹ với p-value cực nhỏ, nghĩa là **ý nghĩa thống kê không bằng ý nghĩa thực tế** (chênh 0,3 độ lệch chuẩn có đáng huấn luyện lại không?); và không có drift thật vẫn báo động 28/30 ngày nếu không hiệu chỉnh. Hiệu chỉnh Bonferroni kéo xuống 3/30 (mức chờ đợi thấp hơn nhưng với 30 ngày thì dao động mẫu bình thường).

## Trong production

- **Chọn đặc trưng quan trọng để giám sát sát sao** (theo độ quan trọng với mô hình), phần còn lại gộp.
- **Cỡ cửa sổ**: đủ lớn để ổn định (PSI nhạy với batch nhỏ), đủ nhỏ để phát hiện sớm.
- **Hai ngưỡng**: ngưỡng thống kê (có thay đổi) và ngưỡng thực dụng (đủ lớn để quan tâm).
- **Yêu cầu bền**: báo động chỉ khi vi phạm nhiều kỳ liên tiếp.
- **Gắn với hành động**: mỗi báo động có quy trình (kiểm tra pipeline dữ liệu trước, rồi mới huấn luyện lại). Nhiều "drift" thực chất là lỗi pipeline (đổi định dạng, giá trị thiếu).
- **Chất lượng thật** khi có nhãn: theo cửa sổ, kèm khoảng tin cậy (bài khoảng tin cậy).

## Lỗi hay gặp

1. **Kiểm định từng đặc trưng không hiệu chỉnh** rồi ngập trong báo động giả.
2. **Nhầm ý nghĩa thống kê với ý nghĩa thực tế**: mẫu lớn thì mọi thay đổi đều "có ý nghĩa".
3. **Tham chiếu lỗi thời**: so với dữ liệu huấn luyện cách đây hai năm.
4. **Huấn luyện lại tự động mỗi khi có báo động** mà không kiểm tra lỗi pipeline.
5. **Chỉ giám sát đầu vào**, không giám sát đầu ra và chất lượng.

## Câu hỏi phỏng vấn thường gặp

1. **Covariate shift, label shift, concept drift khác nhau thế nào?** Gợi ý: P(x), P(y), P(y|x); chỉ cái cuối chắc chắn làm mô hình sai.
2. **Vì sao giám sát nhiều đặc trưng gây báo động giả và xử lý ra sao?** Gợi ý: 1−(1−α)^F; hiệu chỉnh, gộp, yêu cầu bền, ưu tiên đặc trưng quan trọng.
3. **Khi không có nhãn, giám sát chất lượng bằng gì?** Gợi ý: phân phối dự đoán, độ tin cậy, tỉ lệ từ chối, phản hồi người dùng; phân loại miền.
