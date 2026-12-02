---
title: "Alpha trên BRAIN: khung bài để bạn tự điền, kèm mô phỏng ý tưởng trên dữ liệu giả"
track: quant-brain
order: 1
level: intermediate
prerequisites: []
est_minutes: 10
tags: [worldquant, brain, alpha, overfitting, workflow]
sources:
  - title: "WorldQuant BRAIN (trang chủ)"
    url: "https://www.worldquant.com/brain/"
    kind: official
    note: "Dự án KHÔNG đọc tài liệu BRAIN (ADR-0006). Bạn tự mở, tóm tắt vào các khung bên dưới và ghi ngày kiểm tra."
quiz:
  - q: "Theo quy tắc của dự án, một ý tưởng kinh tế được thử tối đa bao nhiêu biến thể trước khi nên đổi sang ý tưởng khác?"
    options:
      - "1"
      - "3"
      - "10"
      - "Không giới hạn"
    answer: 1
    explain: "Quy tắc trong nhật ký alpha là tối đa 3 biến thể mỗi ý tưởng. Biến thể thứ 4 dễ chỉ là chạy theo nhiễu và làm tăng nguy cơ overfitting."
  - q: "Trên dữ liệu giá hoàn toàn ngẫu nhiên, chọn Sharpe tốt nhất trong 3 biến thể thì Sharpe trung bình trong mô phỏng của bài khoảng bao nhiêu?"
    options:
      - "Khoảng 0 (âm nhẹ)"
      - "Khoảng +0,27"
      - "Khoảng +3"
      - "Khoảng +10"
    answer: 1
    explain: "Một biến thể có Sharpe trung bình −0,06, còn tốt nhất trong 3 biến thể có +0,27 và tỉ lệ vượt 1 tăng từ 4,0% lên 10,7%: chọn lọc trên nhiễu tạo ra Sharpe giả."
  - q: "Trong bài này, turnover hằng ngày được định nghĩa thế nào?"
    options:
      - "Tổng |thay đổi trọng số| chia 2, với tổng |trọng số| bằng 1"
      - "Số lệnh trong ngày"
      - "Sharpe nhân căn 252"
      - "Số mã trong danh mục"
    answer: 0
    explain: "Định nghĩa của bài: tổng giá trị tuyệt đối thay đổi trọng số giữa hai ngày rồi chia 2, khi tổng |trọng số| = 1. BRAIN có thể định nghĩa khác; bạn tự đối chiếu."
status: draft
last_verified: null
---

## Vì sao cần biết

> **Lưu ý về nguồn.** Dự án này **không đọc, không kết nối, không tự động hóa** WorldQuant BRAIN (xem ADR-0006). Mọi nội dung đặc thù của BRAIN trong bài này là **khung trống để bạn tự điền** từ tài liệu công khai của họ, kèm link và ngày kiểm tra. Phần còn lại là kiến thức quant *chung* và mô phỏng trên dữ liệu giả, không phải mô tả BRAIN.

Mục tiêu của bạn là alpha qua tiêu chí nộp, đủ đa dạng và ít overfit. Quy trình tốt quan trọng ngang kỹ thuật: ý tưởng kinh tế trước, ít biến thể, ghi nhật ký, nhìn con số bằng sự nghi ngờ.

## Trực giác

Một alpha là một công thức biến dữ liệu thành điểm số cho từng mã mỗi ngày; điểm cao thì mua, thấp thì bán. Công thức nào cũng *có thể* cho Sharpe đẹp trong dữ liệu quá khứ do ngẫu nhiên. Vì vậy một alpha đáng nộp phải có (1) lý do kinh tế, (2) cấu trúc đơn giản, (3) kết quả không phụ thuộc vào một tham số may mắn.

## Cơ chế chi tiết

Các khung dưới đây để **bạn điền** (chưa có nội dung = chưa kiểm chứng):

- **Settings** (vùng đầu tư, vũ trụ mã, decay, neutralization...): *chưa điền.* Nguồn: ... Ngày kiểm tra: ...
- **Toán tử** hay dùng (rank, delta, ts_mean...): *chưa điền; mã dưới đây là bản cài đặt riêng của tôi trên numpy, ngữ nghĩa có thể khác BRAIN.* Nguồn: ... Ngày kiểm tra: ...
- **Các số đo** (Sharpe, Fitness, Turnover, Drawdown, tương quan): *chưa điền định nghĩa chính thức.* Nguồn: ... Ngày kiểm tra: ...
- **Tiêu chí nộp**: *chưa điền.* Nguồn: ... Ngày kiểm tra: ...

Phần kiến thức chung áp dụng bất kể nền tảng:
1. **Ý tưởng trước, biểu thức sau.** Viết ra giả thuyết kinh tế (ai hành xử thế nào, vì sao tạo ra dự báo) *trước* khi gõ biểu thức.
2. **Tối đa 3 biến thể mỗi ý tưởng.** Quy tắc của dự án, nhằm hạn chế chạy theo nhiễu.
3. **Trung hòa** (trừ trung bình cắt ngang) để loại phơi nhiễm thị trường chung.
4. **Turnover** quyết định chi phí: tín hiệu đổi nhanh trả giá cao khi giao dịch thật.

## Ví dụ chạy được

Cài đặt riêng (không phải BRAIN) của một alpha đảo chiều ngắn hạn `-rank(delta(close, 5))` trên giá **giả** ngẫu nhiên, kèm thử "chọn tốt nhất trong 3 biến thể" để thấy rủi ro chọn lọc (cần numpy):

```python
import numpy as np

rng = np.random.default_rng(5)
days, n = 750, 300

# Giá giả ngẫu nhiên (bước đi ngẫu nhiên): không có tín hiệu thật.
returns = rng.normal(0, 0.02, (days, n))
close = 100 * np.exp(returns.cumsum(axis=0))


def rank(x):
    """Xếp hạng cắt ngang theo hàng, chuẩn hóa về [0, 1]."""
    return x.argsort(axis=1).argsort(axis=1) / (x.shape[1] - 1)


def delta(x, d):
    out = np.full_like(x, np.nan)
    out[d:] = x[d:] - x[:-d]
    return out


# Ý tưởng mẫu (kiểu đảo chiều ngắn hạn): -rank(delta(close, 5)), rồi trung hòa (trừ trung bình) và chuẩn hóa tổng |w| = 1
raw = -rank(delta(close, 5)[5:])
w = raw - raw.mean(axis=1, keepdims=True)
w /= np.abs(w).sum(axis=1, keepdims=True)

pnl = (w[:-1] * returns[5 + 1 :]).sum(axis=1)  # trọng số hôm nay ăn lợi nhuận ngày mai
turnover = np.abs(np.diff(w, axis=0)).sum(axis=1) / 2
print(f"Turnover trung bình mỗi ngày: {turnover.mean():.2f}")


# Dữ liệu ngẫu nhiên không có tín hiệu: lặp 300 lần, xem Sharpe của một biến thể và của "biến thể tốt nhất trong 3"
def sharpe_of(px, ret, d):
    ww = -rank(delta(px, d)[d:])
    ww = ww - ww.mean(axis=1, keepdims=True)
    ww /= np.abs(ww).sum(axis=1, keepdims=True)
    p = (ww[:-1] * ret[d + 1 :]).sum(axis=1)
    return p.mean() / p.std(ddof=1) * np.sqrt(252)


one, best = [], []
for _ in range(300):
    ret = rng.normal(0, 0.02, (days, n))
    px = 100 * np.exp(ret.cumsum(axis=0))
    s = [sharpe_of(px, ret, d) for d in (3, 5, 10)]
    one.append(s[1])
    best.append(max(s))
one, best = np.array(one), np.array(best)
print(
    f"một biến thể: Sharpe trung bình {one.mean():+.2f}, độ lệch chuẩn {one.std():.2f}, tỉ lệ Sharpe > 1: {(one > 1).mean():.1%}"
)
print(
    f"tốt nhất trong 3 biến thể: Sharpe trung bình {best.mean():+.2f}, tỉ lệ Sharpe > 1: {(best > 1).mean():.1%}"
)
```

Kết quả khi chạy (2026-12-02):

```
Turnover trung bình mỗi ngày: 0.28
một biến thể: Sharpe trung bình -0.06, độ lệch chuẩn 0.61, tỉ lệ Sharpe > 1: 4.0%
tốt nhất trong 3 biến thể: Sharpe trung bình +0.27, tỉ lệ Sharpe > 1: 10.7%
```

Trên dữ liệu không có tín hiệu, một biến thể có Sharpe trung bình −0,06 với độ lệch chuẩn 0,61; tỉ lệ vượt Sharpe 1 chỉ vì may là 4,0%. Chọn tốt nhất trong 3 biến thể nâng trung bình lên +0,27 và tỉ lệ vượt 1 lên 10,7%. Đây là lý do cần kiểm ngoài mẫu và giới hạn số biến thể.

## Trong production

- Đọc [thư viện alpha](/quant/alpha) để xem ý tưởng, giải nghĩa biểu thức và khi nào chúng hỏng; ghi cú pháp BRAIN tương ứng vào ô "Ghi chú BRAIN" của từng alpha.
- Với mỗi alpha, ghi vào [nhật ký alpha](/quant/journal): ý tưởng, biểu thức, settings, các số đo, nhóm dữ liệu, qua hay trượt và vì sao.
- Theo dõi số **nhóm dữ liệu** đã có alpha qua (mốc 17/1/2027 của lộ trình).
- Đừng tối ưu tham số trên chính phần dữ liệu dùng để chấm.

## Lỗi hay gặp

1. Gõ biểu thức rồi mới nghĩ ra "lý do" (kể chuyện sau khi biết kết quả).
2. Thử hàng chục biến thể của một ý tưởng.
3. Coi định nghĩa trong mã riêng của bạn là định nghĩa của nền tảng.
4. Bỏ qua turnover cho tới khi nộp.
5. Chỉ tin con số trong mẫu.

## Câu hỏi phỏng vấn thường gặp

1. **Hãy trình bày alpha của bạn trong 2 phút.** Xem bài chuẩn bị phỏng vấn trong cùng mục Quant.
2. **Vì sao alpha này nên bền?** Gợi ý: cơ chế kinh tế, độ đơn giản, kiểm ngoài mẫu, ít tham số.
3. **Làm sao bạn biết không phải overfit?** Gợi ý: số lần thử, hiệu chỉnh đa kiểm định, kết quả ở các giai đoạn và vũ trụ khác nhau.
