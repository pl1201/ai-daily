---
title: "Sai số chuẩn của Sharpe, đa kiểm định và vì sao backtest nói dối"
track: quant-statistics
order: 1
level: intermediate
prerequisites: []
est_minutes: 11
tags: [statistics, sharpe, multiple-testing, overfitting, backtest]
sources:
  - title: "SciPy: scipy.stats.false_discovery_control (Benjamini-Hochberg)"
    url: "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.false_discovery_control.html"
    kind: official
  - title: "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality (Bailey, López de Prado)"
    url: "https://papers.ssrn.com/abstract=2460551"
    kind: other
    note: "Trang SSRN chặn bot nên chưa tự đọc toàn văn; mô tả trong bài lấy từ tóm tắt công khai. Bạn hãy đối chiếu."
  - title: "Evaluating Structured Strategy Backtests: Peer Benchmarks, Regime Timing, and Live Performance"
    url: "https://arxiv.org/abs/2604.18821"
    kind: paper
    published: 2026-04-20
    note: "Preprint mới, chưa phản biện; theo tóm tắt, hiệu suất backtest chuyển sang hiệu suất thật rất hạn chế."
  - title: "Implementation Risk in Portfolio Backtesting: A Previously Unquantified Source of Error"
    url: "https://arxiv.org/abs/2603.20319"
    kind: paper
    published: 2026-03-19
    note: "Preprint mới: cùng một chiến lược chạy trên các engine backtest khác nhau cho kết quả lệch khi có chi phí giao dịch."
quiz:
  - q: "Bạn kiểm 20 giả thuyết và muốn kiểm soát xác suất có ít nhất một phát hiện sai bằng Bonferroni ở mức 5%. Ngưỡng p cho mỗi kiểm định là bao nhiêu?"
    options:
      - "0,05"
      - "0,0025"
      - "0,01"
      - "0,25"
    answer: 1
    explain: "Bonferroni dùng ngưỡng α/m = 0,05/20 = 0,0025 cho từng kiểm định. Nó bảo thủ: giảm phát hiện sai nhưng cũng bỏ lỡ nhiều tín hiệu thật."
  - q: "Bạn thử 100 chiến lược hoàn toàn vô giá trị (mỗi cái có Sharpe thật bằng 0) trong 1 năm và chọn cái tốt nhất. Sharpe năm hóa kỳ vọng của nó gần mức nào nhất (theo mô phỏng của bài)?"
    options:
      - "0"
      - "1"
      - "2,5"
      - "5"
    answer: 2
    explain: "Mô phỏng trong bài cho trung bình khoảng 2,5. Chọn cái tốt nhất trong nhiều lần thử cho ra Sharpe cao dù không có tín hiệu thật: đây là thiên lệch chọn lọc."
  - q: "Với lợi nhuận ngày độc lập, Sharpe thật 1, độ lệch chuẩn của Sharpe năm hóa ước lượng từ 5 năm dữ liệu xấp xỉ bao nhiêu?"
    options:
      - "Khoảng 0,45"
      - "Khoảng 0,05"
      - "Khoảng 1,5"
      - "Bằng 0"
    answer: 0
    explain: "SE ≈ 1/√số năm ≈ 0,447 (hệ số 1 + SR_ngày²/2 gần bằng 1). Nghĩa là Sharpe 1 đo từ 5 năm có khoảng tin cậy 95% rộng cỡ ±0,9."
status: draft
last_verified: null
---

## Vì sao cần biết

Một chiến lược có Sharpe 1,5 trong backtest nghe rất hứa hẹn, nhưng câu hỏi đúng là: *đo từ bao nhiêu dữ liệu* và *đã thử bao nhiêu chiến lược để tìm ra nó*? Cả hai đều làm con số đẹp hơn thực tế. Bài này cho bạn ba công cụ định lượng: sai số chuẩn của Sharpe, hiệu chỉnh đa kiểm định, và cảm giác về mức Sharpe "tự nhiên" mà nhiễu tạo ra.

## Trực giác

Sharpe ước lượng từ dữ liệu hữu hạn là một biến ngẫu nhiên, y như điểm đánh giá trên một bộ đề. Một năm dữ liệu cho Sharpe với sai số chuẩn cỡ 1: chiến lược vô giá trị có thể cho +1 hoặc −1 chỉ do may rủi. Nếu bạn thử đủ nhiều chiến lược và giữ cái đẹp nhất, bạn gần như chắc chắn giữ một cái may mắn.

## Cơ chế chi tiết

**Sai số chuẩn của Sharpe.** Với lợi nhuận ngày chuẩn độc lập, $\widehat{SR}_{năm}$ có sai số chuẩn xấp xỉ $\sqrt{252/n}\sqrt{1+SR_{ngày}^2/2}$, với $SR_{ngày}=SR_{năm}/\sqrt{252}$ rất nhỏ nên SE ≈ $1/\sqrt{\text{số năm}}$. Đây là xấp xỉ cho lợi nhuận chuẩn độc lập; dữ liệu thật có đuôi dày và tự tương quan nên SE thật thường lớn hơn (bài này không đo điều đó, hãy kiểm trên dữ liệu của bạn).

**Đa kiểm định.** Với $m$ giả thuyết:
- *Không hiệu chỉnh*: số phát hiện sai kỳ vọng $\approx 0{,}05\,m_0$ với $m_0$ giả thuyết vô giá trị.
- *Bonferroni*: ngưỡng $\alpha/m$; kiểm soát xác suất có *ít nhất một* phát hiện sai (FWER); rất bảo thủ.
- *Holm*: sắp p tăng dần, so với $\alpha/(m-k+1)$ cho phần tử thứ $k$, dừng ở lần đầu thất bại; mạnh hơn Bonferroni, cùng kiểm soát FWER.
- *Benjamini-Hochberg (BH)*: sắp p tăng dần, nhận mọi giả thuyết tới $k$ lớn nhất có $p_{(k)}\le \alpha k/m$; kiểm soát *tỉ lệ phát hiện sai* (FDR), thường giữ được nhiều tín hiệu thật hơn. SciPy có sẵn `false_discovery_control`; tài liệu nêu BH cho dữ liệu độc lập hoặc tương quan dương.

**Deflated Sharpe Ratio (DSR).** Theo tóm tắt công khai của Bailey và López de Prado, DSR điều chỉnh ngưỡng ý nghĩa của Sharpe theo số lần thử, độ lệch và độ nhọn của lợi nhuận. Ý tưởng: càng thử nhiều, Sharpe tốt nhất "phải" cao hơn mới đáng tin. Tôi chưa đọc được bài gốc nên bài này không trình bày công thức; hãy đọc nguồn trước khi dùng.

## Ví dụ chạy được

Ba thí nghiệm trong một đoạn mã (cần numpy): (1) SE của Sharpe, (2) Sharpe tốt nhất trong $k$ chiến lược vô giá trị, (3) 100 giả thuyết với 10 tín hiệu thật ($z\sim N(3,1)$) so sánh các cách hiệu chỉnh.

```python
import numpy as np

rng = np.random.default_rng(11)

# 1) Sai số chuẩn của Sharpe năm hóa. Với lợi nhuận ngày chuẩn độc lập: SE ≈ sqrt(252 / n) * sqrt(1 + SR_ngày^2 / 2)
true_sr, years = 1.0, 5
n = 252 * years
mu, sigma = true_sr / 252, 1 / np.sqrt(252)  # Sharpe năm bằng 1, lợi nhuận ngày chuẩn độc lập
r = rng.normal(mu, sigma, (20_000, n))
sr_hat = r.mean(axis=1) / r.std(axis=1, ddof=1) * np.sqrt(252)
sr_day = true_sr / np.sqrt(252)
formula = np.sqrt(252 / n) * np.sqrt(1 + sr_day**2 / 2)
print(
    f"Sharpe thật {true_sr}, {years} năm: độ lệch chuẩn của Sharpe ước lượng {sr_hat.std():.3f}, công thức {formula:.3f}"
)

# 2) Thử nhiều chiến lược vô giá trị: Sharpe tốt nhất sau 1 năm
trials = 5_000
for k in (1, 10, 100, 1000):
    r = rng.normal(0, sigma, (trials, k, 252))
    sr = r.mean(axis=2) / r.std(axis=2, ddof=1) * np.sqrt(252)
    print(
        f"tốt nhất trong {k:>4} chiến lược vô giá trị: Sharpe trung bình {sr.max(axis=1).mean():.2f}"
    )


# 3) Đa kiểm định: 100 giả thuyết, 90 vô giá trị + 10 có tín hiệu thật (z ~ N(3,1))
def pvals(z):
    from math import erf, sqrt

    return np.array([1 - erf(abs(v) / sqrt(2)) for v in z])  # p hai phía


def holm(p, alpha):
    order = np.argsort(p)
    m = len(p)
    ok = np.zeros(m, dtype=bool)
    for rank, idx in enumerate(order):
        if p[idx] <= alpha / (m - rank):
            ok[idx] = True
        else:
            break
    return ok


def bh(p, alpha):
    m = len(p)
    order = np.argsort(p)
    passed = p[order] <= alpha * (np.arange(1, m + 1) / m)
    k = np.nonzero(passed)[0].max() + 1 if passed.any() else 0
    ok = np.zeros(m, dtype=bool)
    ok[order[:k]] = True
    return ok


reps, results = (
    400,
    {"không hiệu chỉnh": [0, 0], "Bonferroni": [0, 0], "Holm": [0, 0], "BH": [0, 0]},
)
for _ in range(reps):
    z = np.concatenate([rng.normal(0, 1, 90), rng.normal(3, 1, 10)])
    p = pvals(z)
    picks = {
        "không hiệu chỉnh": p <= 0.05,
        "Bonferroni": p <= 0.05 / 100,
        "Holm": holm(p, 0.05),
        "BH": bh(p, 0.05),
    }
    for name, ok in picks.items():
        results[name][0] += ok[:90].sum()  # phát hiện sai
        results[name][1] += ok[90:].sum()  # phát hiện đúng
for name, (false, true) in results.items():
    print(f"{name:<17} phát hiện đúng {true / reps:4.1f}/10, phát hiện sai {false / reps:4.2f}/90")
```

Kết quả khi chạy (2026-12-02):

```
Sharpe thật 1.0, 5 năm: độ lệch chuẩn của Sharpe ước lượng 0.448, công thức 0.448
tốt nhất trong    1 chiến lược vô giá trị: Sharpe trung bình -0.01
tốt nhất trong   10 chiến lược vô giá trị: Sharpe trung bình 1.53
tốt nhất trong  100 chiến lược vô giá trị: Sharpe trung bình 2.53
tốt nhất trong 1000 chiến lược vô giá trị: Sharpe trung bình 3.29
không hiệu chỉnh  phát hiện đúng  8.5/10, phát hiện sai 4.38/90
Bonferroni        phát hiện đúng  3.2/10, phát hiện sai 0.03/90
Holm              phát hiện đúng  3.2/10, phát hiện sai 0.04/90
BH                phát hiện đúng  5.0/10, phát hiện sai 0.29/90
```

Đọc kết quả: (1) công thức khớp mô phỏng. (2) Thử nhiều hơn thì "Sharpe tốt nhất" tăng dù không có tín hiệu: 100 chiến lược vô giá trị cho trung bình 2,53 sau 1 năm. (3) Không hiệu chỉnh bắt được nhiều tín hiệu thật nhất nhưng kèm trung bình 4,38 phát hiện sai; Bonferroni và Holm gần như không có phát hiện sai nhưng chỉ giữ 3,2/10 tín hiệu thật; BH cân bằng hơn (5,0/10 đúng, 0,29 sai).

## Trong production

- Ghi lại **số lần bạn đã thử** (kể cả biến thể bỏ đi): đó là $m$ cho mọi hiệu chỉnh. Nhật ký alpha của dự án phục vụ đúng việc này, kèm quy tắc tối đa 3 biến thể mỗi ý tưởng.
- Tách dữ liệu *trong mẫu* và *ngoài mẫu* trước khi thử; ngoài mẫu chỉ nhìn một lần.
- Theo paper 2604.18821 (preprint, 2026-04), hiệu suất backtest chuyển sang thực tế hạn chế, càng cho thấy cần thận trọng với con số backtest đơn lẻ.
- Theo paper 2603.20319 (preprint, 2026-03), cùng một chiến lược chạy trên các engine khác nhau có thể lệch khi tính chi phí giao dịch; kiểm tra kết quả bằng hai cài đặt độc lập khi có thể.

## Lỗi hay gặp

1. Báo Sharpe không kèm số năm dữ liệu hoặc sai số chuẩn.
2. Chọn cái tốt nhất sau nhiều lần thử mà không hiệu chỉnh.
3. Nhầm FWER (Bonferroni, Holm) với FDR (BH).
4. Coi các lần thử là độc lập trong khi chúng là biến thể của cùng một ý tưởng (tương quan cao): số lần thử *hiệu dụng* nhỏ hơn số lần thử.
5. Dùng ngoài mẫu nhiều lần để tinh chỉnh, biến nó thành trong mẫu.

## Câu hỏi phỏng vấn thường gặp

1. **Sharpe 1 đo từ 2 năm có đáng tin không?** Gợi ý: SE ≈ $1/\sqrt2\approx0{,}71$; khoảng 95% khoảng ±1,4, gồm cả 0.
2. **Bonferroni khác BH thế nào, khi nào dùng cái nào?** Gợi ý: FWER so với FDR; BH khi chấp nhận một tỉ lệ nhỏ phát hiện sai để giữ sức mạnh.
3. **Vì sao thử 1000 biến thể của một alpha làm Sharpe tốt nhất không đáng tin?** Gợi ý: cực đại của nhiều biến ngẫu nhiên tăng theo số lần thử; cần điều chỉnh theo số lần thử.
