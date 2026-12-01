---
title: "Khoảng tin cậy cho điểm đánh giá: đừng tin CLT khi mẫu nhỏ"
track: evaluation-stats
order: 2
level: intermediate
prerequisites: [evaluation-stats/eval-set-design-and-contamination]
est_minutes: 9
tags: [statistics, confidence-interval, bootstrap, evaluation, uncertainty]
sources:
  - title: "SciPy: scipy.stats.bootstrap"
    url: "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html"
    kind: official
  - title: "Position: Don't Use the CLT in LLM Evals With Fewer Than a Few Hundred Datapoints"
    url: "https://arxiv.org/abs/2503.01747"
    kind: paper
    published: 2025-03-03
  - title: "Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations"
    url: "https://arxiv.org/abs/2411.00640"
    kind: paper
    published: 2024-11-01
quiz:
  - q: "Bộ đánh giá 30 câu, mô hình đúng 28 câu. Khoảng tin cậy theo công thức CLT (p ± 1,96·√(p(1−p)/n)) có vấn đề gì?"
    options:
      - "Không có vấn đề, 30 là đủ lớn"
      - "Có thể quá hẹp và hoạt động kém khi n nhỏ hoặc p gần 0/1; nên dùng Wilson hoặc bootstrap"
      - "Luôn quá rộng"
      - "Chỉ dùng được cho hồi quy"
    answer: 1
    explain: "Theo paper, khoảng CLT 'dramatically underestimating uncertainty' trong dữ liệu nhỏ. Mô phỏng trong bài: với p thật 0,9 và n=30, khoảng CLT 95% chỉ phủ 82%."
  - q: "Bạn tăng gấp 4 lần số câu đánh giá. Sai số chuẩn (SE) của điểm trung bình thay đổi thế nào?"
    options:
      - "Giảm 4 lần"
      - "Giảm 2 lần"
      - "Không đổi"
      - "Tăng 2 lần"
    answer: 1
    explain: "SE tỉ lệ 1/√n. Gấp 4 lần mẫu thì SE giảm √4 = 2 lần. Muốn nửa độ rộng khoảng tin cậy thì cần gấp 4 lần số câu."
  - q: "Bootstrap phân vị dùng để làm gì trong đánh giá?"
    options:
      - "Huấn luyện mô hình"
      - "Lấy mẫu lại có hoàn lại từ các câu đã chấm để ước lượng độ biến thiên của điểm số mà không cần giả định phân phối chuẩn"
      - "Tăng dữ liệu bằng cách sinh câu mới"
      - "Chọn siêu tham số"
    answer: 1
    explain: "Lấy mẫu lại các câu có hoàn lại nhiều lần, tính điểm mỗi lần, rồi lấy phân vị 2,5% và 97,5% làm khoảng 95%. Linh hoạt cho nhiều chỉ số."
status: draft
last_verified: null
---

## Vì sao cần biết

"Mô hình A đạt 87%, B đạt 84%, vậy A tốt hơn" là kết luận sai nếu khoảng tin cậy của hai điểm chồng lên nhau rộng. Bộ đánh giá hữu hạn là một **mẫu** từ vô số câu hỏi có thể có; điểm số là ước lượng có sai số. Nếu không báo sai số, bạn dễ chọn mô hình dựa trên nhiễu. Bài này cho bạn cách tính khoảng tin cậy đáng tin khi bộ đánh giá nhỏ, tình huống rất phổ biến với bộ đánh giá riêng.

## Trực giác

Hãy hình dung bạn lấy 30 câu bất kỳ từ một "ngân hàng đề" vô hạn và đo điểm. Lấy lại 30 câu khác sẽ ra điểm khác. Độ chênh giữa các lần là sai số lấy mẫu. Mẫu càng nhỏ, điểm càng "lắc". Khoảng tin cậy trả lời: "nếu lặp lại thí nghiệm, điểm thật nằm trong khoảng này với tần suất 95%".

## Cơ chế chi tiết

Miller coi mỗi câu hỏi là một mẫu rút từ một "siêu quần thể" chưa thấy, và đưa công thức để phân tích dữ liệu đánh giá, đo chênh lệch giữa hai mô hình và lập kế hoạch thí nghiệm.

**Sai số chuẩn** của tỉ lệ đúng `p` trên `n` câu: `SE = √(p(1−p)/n)`; tỉ lệ nghịch với `√n`.

**Ba cách tạo khoảng 95%:**
- **CLT/Wald**: `p ± 1,96·SE`. Đơn giản, đúng khi `n` lớn và `p` không sát 0/1. Paper "Don't Use the CLT" cho thấy với tập vài chục đến vài trăm câu thường **quá hẹp**.
- **Wilson**: điều chỉnh khoảng cho tỉ lệ, hoạt động tốt hơn ở `n` nhỏ và `p` sát biên.
- **[Bootstrap](/glossary/bootstrap) phân vị**: lấy mẫu lại có hoàn lại các câu, tính điểm mỗi lần, lấy phân vị 2,5% và 97,5%. Linh hoạt cho nhiều chỉ số (F1, điểm rubric trung bình).

**Điểm thật có thể chùm**: nhiều câu từ cùng nguồn (cùng tài liệu, cùng người dùng) tương quan với nhau nên số mẫu độc lập thấp hơn `n`; cần bootstrap theo cụm (lấy mẫu lại theo tài liệu thay vì theo câu).

## Ví dụ chạy được

Mô phỏng độ phủ: tạo nhiều bộ đánh giá 30 câu từ một mô hình có độ chính xác thật 0,9 và xem khoảng 95% nào thật sự chứa 0,9 khoảng 95% số lần (cần numpy):

```python
import numpy as np

rng = np.random.default_rng(0)


def clt_ci(x):
    p, n = x.mean(), len(x)
    se = np.sqrt(p * (1 - p) / n)
    return p - 1.96 * se, p + 1.96 * se


def wilson_ci(x, z=1.96):
    n, p = len(x), x.mean()
    den = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / den
    return centre - half, centre + half


def bootstrap_ci(x, B=1000):
    means = rng.choice(x, (B, len(x))).mean(axis=1)
    return tuple(np.percentile(means, [2.5, 97.5]))


TRUE_P, N, TRIALS = 0.90, 30, 2000
hits = {"CLT": 0, "Wilson": 0, "bootstrap": 0}
for _ in range(TRIALS):
    x = (rng.random(N) < TRUE_P).astype(float)
    for name, f in (("CLT", clt_ci), ("Wilson", wilson_ci), ("bootstrap", bootstrap_ci)):
        lo, hi = f(x)
        hits[name] += lo <= TRUE_P <= hi
for name, h in hits.items():
    print(f"{name:<10} phủ {h / TRIALS:.1%} (danh nghĩa 95%)")
```

Kết quả khi chạy (2026-12-01):

```
CLT        phủ 82.2% (danh nghĩa 95%)
Wilson     phủ 97.0% (danh nghĩa 95%)
bootstrap  phủ 95.4% (danh nghĩa 95%)
```

Khoảng CLT chỉ chứa giá trị thật 82% số lần thay vì 95%, đúng như cảnh báo của paper. Wilson hơi thận trọng (phủ nhiều hơn danh nghĩa), bootstrap sát danh nghĩa trong thí nghiệm này. Kết quả của bạn sẽ đổi theo `p`, `n` và seed.

## Trong production

- **Luôn báo khoảng tin cậy** cạnh điểm; nếu hai khoảng chồng nhiều, đừng kết luận "tốt hơn".
- **Tập nhỏ (dưới vài trăm)**: dùng Wilson hoặc bootstrap, không dùng CLT. Với bootstrap trong Python dùng `scipy.stats.bootstrap`.
- **Điểm rubric/LLM-judge** (không phải đúng/sai): bootstrap theo câu; nếu có nhiều lần chạy trên cùng câu (nhiều seed), tính biến thiên theo cả hai nguồn.
- **Lập kế hoạch cỡ mẫu**: muốn nhận ra chênh lệch 3 điểm ở mức 95% thường cần hàng nghìn câu nếu so độc lập; so ghép cặp (bài sau) giảm đáng kể.
- **Dữ liệu chùm**: bootstrap theo cụm.

## Lỗi hay gặp

1. **Báo điểm một con số** trên tập 50 câu.
2. **Dùng CLT mặc định** vì mọi thư viện đều có sẵn.
3. **Coi khoảng không chồng lên nhau là điều kiện cần** để khác biệt có ý nghĩa; hai khoảng chồng nhẹ vẫn có thể có khác biệt đáng kể; dùng kiểm định/khoảng cho *chênh lệch* ghép cặp.
4. **Bỏ qua tương quan giữa các câu** cùng nguồn.
5. **Nhiều lần "thử prompt" rồi chọn tốt nhất** (chọn theo nhiễu); điểm tốt nhất bị thổi phồng.

## Câu hỏi phỏng vấn thường gặp

1. **Vì sao CLT kém ở tập đánh giá nhỏ?** Gợi ý: xấp xỉ chuẩn cần n lớn; với p sát biên và n nhỏ phân phối lệch, SE ước từ chính mẫu nên đánh giá thấp bất định.
2. **Cần bao nhiêu câu để phân biệt hai mô hình hơn kém nhau 2 điểm?** Gợi ý: tính từ SE; độc lập cần nhiều, ghép cặp ít hơn nhiều; mối quan hệ 1/√n.
3. **Bootstrap hoạt động thế nào và khi nào hỏng?** Gợi ý: lấy mẫu lại có hoàn lại; kém khi mẫu rất nhỏ hoặc dữ liệu chùm mà bỏ qua cấu trúc.
