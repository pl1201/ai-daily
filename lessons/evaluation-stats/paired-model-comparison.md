---
title: "So sánh hai mô hình: ghép cặp trên cùng câu hỏi và kiểm định McNemar"
track: evaluation-stats
order: 3
level: intermediate
prerequisites: [evaluation-stats/confidence-intervals-for-evals]
est_minutes: 9
tags: [statistics, paired-test, mcnemar, evaluation, significance, model-comparison]
sources:
  - title: "statsmodels: McNemar test"
    url: "https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html"
    kind: official
  - title: "SciPy: scipy.stats.binomtest"
    url: "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html"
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
  - q: "Hai mô hình được chạy trên CÙNG 400 câu. Vì sao nên phân tích theo cặp (theo từng câu) thay vì so hai điểm trung bình độc lập?"
    options:
      - "Vì ghép cặp cho điểm trung bình cao hơn"
      - "Vì câu khó/dễ ảnh hưởng cả hai mô hình; phân tích theo hiệu từng câu loại bỏ phần biến thiên chung, giảm sai số chuẩn"
      - "Vì thư viện chỉ hỗ trợ ghép cặp"
      - "Vì ghép cặp không cần tính p-value"
    answer: 1
    explain: "Độ khó của câu là nguồn nhiễu chung. Hiệu theo câu (a_i − b_i) khử nhiễu chung này. Trong mô phỏng của bài, SE ghép cặp nhỏ hơn khoảng 6 lần so với cách không ghép."
  - q: "Trong bảng 2×2 của McNemar, những ô nào mang thông tin để phân biệt hai mô hình?"
    options:
      - "Ô cả hai cùng đúng"
      - "Hai ô bất đồng: chỉ A đúng và chỉ B đúng"
      - "Ô cả hai cùng sai"
      - "Tất cả bốn ô như nhau"
    answer: 1
    explain: "Các câu cả hai đúng hoặc cả hai sai không cho biết mô hình nào hơn. McNemar chỉ xét các câu bất đồng; nếu không có chênh lệch thật, hai ô này kỳ vọng bằng nhau."
  - q: "Có 5 câu bất đồng, cả 5 đều là 'chỉ A đúng'. P-value hai phía của kiểm định chính xác (nhị thức, xác suất 0,5) là bao nhiêu?"
    options:
      - "0,0010"
      - "0,0625"
      - "0,5000"
      - "1,0000"
    answer: 1
    explain: "Xác suất tất cả 5 rơi về một phía là 0,5^5 = 0,03125; hai phía nhân đôi thành 0,0625. Chưa đạt ngưỡng 0,05 dù A có vẻ vượt trội: dữ liệu bất đồng quá ít."
status: draft
last_verified: null
---

## Vì sao cần biết

Phần lớn quyết định thực tế là **so sánh hai thứ** (mô hình mới với cũ, prompt A với B) trên cùng bộ câu hỏi. Cách so sai (coi hai điểm là độc lập) vừa lãng phí dữ liệu vừa cho khoảng tin cậy rộng không cần thiết; cách so đúng (theo cặp) cho kết luận mạnh hơn với cùng số câu. Đây là bài chốt các kỹ thuật thống kê dùng hằng ngày cho việc "mô hình mới có thật sự tốt hơn không".

## Trực giác

Hai học sinh làm cùng một đề. Nếu chỉ so điểm tổng, bạn bị nhiễu bởi độ khó của đề. Nhưng nếu nhìn **từng câu mà hai bạn làm khác nhau**, bạn thấy ngay ai hơn: câu cả hai đều đúng hoặc đều sai không giúp phân biệt. Ghép cặp là chỉ nhìn phần bất đồng.

## Cơ chế chi tiết

Với câu `i`, `aᵢ` và `bᵢ` là đúng (1) hoặc sai (0) của mô hình A và B. Có bốn loại câu: cả hai đúng, chỉ A đúng, chỉ B đúng, cả hai sai.

**Khoảng tin cậy cho hiệu:** xét `dᵢ = aᵢ − bᵢ` rồi tính trung bình và sai số chuẩn của `d`. Phương sai của hiệu nhỏ hơn nhiều khi `a` và `b` tương quan dương (hầu như luôn đúng vì câu khó thì cả hai cùng khó).

**Kiểm định McNemar:** đếm `n_AB` (chỉ A đúng) và `n_BA` (chỉ B đúng). Dưới giả thuyết "hai mô hình như nhau", mỗi câu bất đồng nghiêng về A với xác suất 0,5, nên `n_AB ~ Binomial(n_AB + n_BA, 0,5)`. Bản chính xác (exact) dùng phân phối nhị thức; bản xấp xỉ dùng thống kê chi bình phương, kém tin cậy khi số câu bất đồng ít.

**Khi điểm không phải đúng/sai** (rubric, LLM-judge): dùng hiệu theo câu và bootstrap theo câu; vẫn là ghép cặp.

**Nhiều so sánh:** nếu thử nhiều prompt/mô hình rồi chọn cái tốt nhất, p-value cần hiệu chỉnh (Bonferroni, Holm) hoặc giữ tập test riêng cho lựa chọn cuối.

```mermaid
flowchart TD
  D[Điểm từng câu của A và B] --> C{Loại điểm}
  C -->|đúng/sai| M[Đếm ô bất đồng\nMcNemar exact]
  C -->|số liên tục| B[Hiệu theo câu\nbootstrap CI]
  M --> R[p-value + khoảng cho hiệu]
  B --> R
  R --> Q{Khoảng có chứa 0?}
  Q -->|có| N[Chưa đủ bằng chứng]
  Q -->|không| Y[Có khác biệt;\nxem độ lớn có đáng không]
```

## Ví dụ chạy được

Mô phỏng (cần numpy): mô hình B kém A khoảng 2 điểm phần trăm, cả hai cùng "gặp may rủi" trên mỗi câu qua biến `u`. So SE ghép cặp với không ghép, và tính p-value McNemar chính xác bằng `math.comb`:

```python
import math
import numpy as np

rng = np.random.default_rng(1)
N = 400
p_a = rng.uniform(0.45, 0.95, N)                 # mỗi câu có độ khó riêng
p_b = np.clip(p_a - 0.02, 0, 1)                  # B kém A khoảng 2 điểm
u = rng.random(N)                                # cùng một "may rủi" cho cả hai mô hình trên mỗi câu
a = (u < p_a).astype(float)
b = (u < p_b).astype(float)

diff = a - b
se_paired = diff.std(ddof=1) / np.sqrt(N)
se_unpaired = np.sqrt(a.var(ddof=1) / N + b.var(ddof=1) / N)
print(f"A={a.mean():.3f}  B={b.mean():.3f}  chênh={diff.mean():+.3f}")
print(f"SE ghép cặp   = {se_paired:.4f}")
print(f"SE không ghép = {se_unpaired:.4f}  (gấp {se_unpaired / se_paired:.1f} lần)")

only_a = int(((a == 1) & (b == 0)).sum())
only_b = int(((a == 0) & (b == 1)).sum())
n = only_a + only_b
k = min(only_a, only_b)
p_value = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2**n)   # McNemar exact, hai phía
print(f"chỉ A đúng: {only_a}, chỉ B đúng: {only_b}, p-value exact = {p_value:.4f}")
```

Kết quả khi chạy (2026-12-01):

```
A=0.662  B=0.650  chênh=+0.013
SE ghép cặp   = 0.0056
SE không ghép = 0.0336  (gấp 6.0 lần)
chỉ A đúng: 5, chỉ B đúng: 0, p-value exact = 0.0625
```

Dữ liệu mô phỏng có tương quan rất mạnh giữa hai mô hình (cùng `u`), nên mức giảm 6 lần là một trường hợp cực đoan; với hai mô hình khác nhau nhiều, tương quan thấp hơn và lợi ích nhỏ hơn. Dù vậy, chênh lệch 1,3 điểm với 400 câu vẫn chưa đạt `p < 0,05` vì chỉ có 5 câu bất đồng: ghép cặp cải thiện độ nhạy, không biến chênh lệch nhỏ thành chắc chắn.

## Trong production

- **Chạy cả hai mô hình trên cùng bộ câu** và lưu điểm từng câu (không chỉ trung bình); ghép cặp là việc rẻ nhất để tăng độ nhạy.
- **Báo ba thứ**: chênh lệch, khoảng tin cậy của chênh lệch, và kích thước hiệu ứng có đáng triển khai không (chi phí đổi mô hình).
- **Quy tắc quyết định trước**: đặt ngưỡng (ví dụ "đổi nếu cận dưới của khoảng > −1 điểm và chi phí giảm") trước khi xem dữ liệu.
- **Nhiều lần chạy** (nhiều seed, nhiệt độ > 0): trung bình các lần chạy cho mỗi câu trước khi so, hoặc mô hình hóa cả biến thiên giữa các lần chạy.
- **Chạy lại khi dữ liệu mới**: kết luận chỉ đúng với phân phối của bộ test.

## Lỗi hay gặp

1. **So hai điểm trung bình bằng khoảng tin cậy độc lập** rồi thấy "chồng lên nhau" và kết luận không khác, trong khi kiểm định ghép cặp cho thấy có khác.
2. **Dùng McNemar xấp xỉ khi số câu bất đồng dưới ~25**; dùng bản exact.
3. **Chọn prompt tốt nhất trên cùng tập rồi báo p-value** (không hiệu chỉnh nhiều so sánh).
4. **Không lưu điểm theo câu**, nên không thể ghép cặp về sau.
5. **Nhầm "không có bằng chứng khác" với "bằng nhau"**; chưa đủ bằng chứng chỉ là chưa đủ.

## Câu hỏi phỏng vấn thường gặp

1. **Vì sao ghép cặp mạnh hơn không ghép?** Gợi ý: phương sai của hiệu `Var(a−b) = Var(a)+Var(b)−2Cov(a,b)`, tương quan dương làm giảm.
2. **McNemar kiểm tra giả thuyết gì và dùng dữ liệu nào?** Gợi ý: hai mô hình có cùng tỉ lệ đúng; chỉ dùng các câu bất đồng; dưới H0 chia 50/50.
3. **Bạn thử 10 prompt và chọn cái tốt nhất. Cần lưu ý gì?** Gợi ý: nhiều so sánh làm tăng dương tính giả; hiệu chỉnh hoặc xác nhận trên tập test riêng.
