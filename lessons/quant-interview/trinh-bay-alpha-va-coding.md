---
title: "Chuẩn bị phỏng vấn quant: trình bày một alpha trong 2 phút và coding thống kê cuộn"
track: quant-interview
order: 1
level: intermediate
prerequisites: []
est_minutes: 9
tags: [interview, python, cpp, rolling-statistics, presentation]
sources:
  - title: "Python: collections.deque"
    url: "https://docs.python.org/3/library/collections.html#collections.deque"
    kind: official
  - title: "cppreference: std::nth_element"
    url: "https://en.cppreference.com/w/cpp/algorithm/nth_element"
    kind: official
quiz:
  - q: "Vì sao tính phương sai bằng E[x²] − (E[x])² có thể sai nghiêm trọng khi dữ liệu có trung bình rất lớn so với độ lệch chuẩn?"
    options:
      - "Hai số lớn gần bằng nhau bị trừ nhau nên mất độ chính xác (triệt tiêu số học)"
      - "Vì phương sai luôn âm"
      - "Vì Python làm tròn lên"
      - "Vì numpy không hỗ trợ"
    answer: 0
    explain: "Trong ví dụ của bài, dữ liệu quanh 1e9 với độ lệch chuẩn 1: công thức ngây thơ cho 0,0000 còn Welford cho 0,9942. Welford cập nhật theo độ lệch so với trung bình đang chạy nên ổn định."
  - q: "Độ phức tạp thời gian của việc cập nhật độ lệch chuẩn cửa sổ trượt kích thước w bằng cách cộng/trừ tổng và tổng bình phương là?"
    options:
      - "O(1) mỗi phần tử"
      - "O(w) mỗi phần tử"
      - "O(w log w) mỗi phần tử"
      - "O(w²) mỗi phần tử"
    answer: 0
    explain: "Chỉ cần thêm phần tử mới và trừ phần tử cũ khỏi hai tổng nên O(1). Cách tính lại toàn cửa sổ mỗi bước là O(w); lưu ý cách cộng/trừ cần cẩn thận về độ chính xác số học."
  - q: "Khi trình bày một alpha trong 2 phút, nên mở đầu bằng gì?"
    options:
      - "Ý tưởng kinh tế và vì sao có tín hiệu"
      - "Danh sách mọi tham số"
      - "Kết quả Sharpe trong mẫu"
      - "Mã nguồn"
    answer: 0
    explain: "Người nghe cần biết giả thuyết trước: nó cho họ khung để đánh giá phần còn lại. Số liệu trong mẫu không có ý nghĩa nếu thiếu lý do và kiểm ngoài mẫu."
status: draft
last_verified: null
---

## Vì sao cần biết

Phỏng vấn quant thường có hai phần dễ chuẩn bị mà nhiều người bỏ qua: **trình bày một alpha của chính bạn** trong khoảng 2 phút, và **một bài coding ngắn** về thống kê trượt hoặc xử lý chuỗi thời gian. Cả hai chấm khả năng giao tiếp rõ ràng và cẩn thận với số, không phải kiến thức hiếm.

## Trực giác

Người phỏng vấn không thể kiểm backtest của bạn; họ kiểm xem bạn *hiểu* alpha của mình đến đâu: vì sao nó tồn tại, khi nào hỏng, bạn đã làm gì để không tự lừa mình. Còn bài coding kiểm xem bạn viết đúng, đủ nhanh và biết điểm yếu số học.

## Cơ chế chi tiết

**Khung trình bày 2 phút** (khoảng 20 giây mỗi ý):
1. *Ý tưởng kinh tế*: ai hành xử thế nào khiến giá lệch, vì sao lệch này kéo dài đủ để khai thác.
2. *Dữ liệu và xây dựng*: dùng dữ liệu gì, biến đổi gì, trung hòa gì.
3. *Bằng chứng*: các số đo chính, kèm *số lần thử* (bạn đã thử bao nhiêu biến thể) và kết quả ngoài mẫu.
4. *Rủi ro và điểm hỏng*: khi nào tín hiệu mất (chế độ thị trường, crowding, chi phí).
5. *Bước tiếp theo*: bạn sẽ cải tiến gì.

Dùng chế độ "Luyện trình bày" trong [nhật ký alpha](/quant/journal) để bấm giờ 2 phút trên một alpha đã qua.

**Coding hay gặp** (Python hoặc C++): thống kê cửa sổ trượt (trung bình, độ lệch chuẩn, trung vị), max drawdown, tính tương quan, dedupe/ghép chuỗi thời gian. Điểm cần nhắc: dùng `collections.deque` để thêm/bỏ hai đầu O(1); với trung vị trong C++ có `std::nth_element` (trung bình tuyến tính, không sắp xếp toàn bộ); với phương sai dùng Welford thay vì $E[x^2]-E[x]^2$.

## Ví dụ chạy được

Ba hàm hay bị hỏi: độ lệch chuẩn cửa sổ trượt O(1) mỗi phần tử, Welford, và max drawdown. Mã kiểm bản O(1) với numpy và cho thấy công thức ngây thơ mất độ chính xác (cần numpy):

```python
from collections import deque

import numpy as np


class RollingStats:
    """Trung bình và độ lệch chuẩn cửa sổ trượt trong O(1) mỗi phần tử (cộng/trừ tổng và tổng bình phương)."""

    def __init__(self, window):
        self.window = window
        self.buf = deque()
        self.s = 0.0
        self.s2 = 0.0

    def push(self, x):
        self.buf.append(x)
        self.s += x
        self.s2 += x * x
        if len(self.buf) > self.window:
            old = self.buf.popleft()
            self.s -= old
            self.s2 -= old * old
        n = len(self.buf)
        mean = self.s / n
        var = max(self.s2 / n - mean * mean, 0.0) * n / (n - 1) if n > 1 else float("nan")
        return mean, var**0.5


def welford(xs):
    """Một lượt, ổn định số: trung bình và phương sai mẫu."""
    n, mean, m2 = 0, 0.0, 0.0
    for x in xs:
        n += 1
        d = x - mean
        mean += d / n
        m2 += d * (x - mean)
    return mean, m2 / (n - 1)


def max_drawdown(equity):
    peak, worst = equity[0], 0.0
    for v in equity:
        peak = max(peak, v)
        worst = min(worst, v / peak - 1)
    return worst


rng = np.random.default_rng(1)
x = rng.normal(0, 1, 1000)

rs = RollingStats(20)
fast = [rs.push(v)[1] for v in x]
slow = [x[max(0, i - 19) : i + 1].std(ddof=1) if i > 0 else float("nan") for i in range(len(x))]
err = np.nanmax(np.abs(np.array(fast) - np.array(slow)))
print(f"độ lệch chuẩn cửa sổ 20: sai khác lớn nhất giữa bản O(1) và bản numpy = {err:.1e}")

big = 1e9 + rng.normal(
    0, 1, 100_000
)  # dữ liệu lệch xa 0: công thức E[x^2] - E[x]^2 mất độ chính xác
naive = (big**2).mean() - big.mean() ** 2
print(f"phương sai đúng ≈ 1: Welford {welford(big)[1]:.4f}, công thức ngây thơ {naive:.4f}")

equity = np.cumprod(1 + rng.normal(0.0004, 0.01, 1000))
print(f"max drawdown của đường vốn mô phỏng: {max_drawdown(equity):.1%}")
```

Kết quả khi chạy (2026-12-02):

```
độ lệch chuẩn cửa sổ 20: sai khác lớn nhất giữa bản O(1) và bản numpy = 1.3e-15
phương sai đúng ≈ 1: Welford 0.9942, công thức ngây thơ 0.0000
max drawdown của đường vốn mô phỏng: -18.8%
```

Bản O(1) khớp numpy tới sai số máy. Công thức ngây thơ cho 0,0000 trong khi đáp án đúng gần 1: hai số cỡ $10^{18}$ trừ nhau mất hết chữ số có nghĩa. Lưu ý bản cộng/trừ tổng bình phương cũng có thể tích lũy sai số trên chuỗi rất dài hoặc lệch xa 0; trong thực tế nên trừ một mốc (ví dụ trung bình cửa sổ đầu) trước.

## Trong production

- Hàm thống kê trượt chạy trên hàng triệu điểm: O(1) mỗi phần tử khác biệt giữa vài giây và vài giờ.
- Luôn kiểm bản nhanh với bản chậm-đúng trên dữ liệu ngẫu nhiên (như mã trên).
- Với dữ liệu thiếu (NaN), quyết định trước: bỏ qua, điền, hay làm hỏng kết quả.

## Lỗi hay gặp

1. Mở đầu phần trình bày bằng con số Sharpe thay vì ý tưởng.
2. Không nêu số lần thử và kết quả ngoài mẫu.
3. Dùng công thức phương sai ngây thơ trên dữ liệu lệch xa 0.
4. Sai chỉ số cửa sổ (off-by-one), hoặc nhìn dữ liệu tương lai (look-ahead).
5. Không xử lý cửa sổ chưa đầy.

## Câu hỏi phỏng vấn thường gặp

1. **Viết hàm trung vị trượt trong C++.** Gợi ý: hai heap hoặc cây thống kê thứ tự; so sánh với `nth_element` mỗi bước O(w).
2. **Tính max drawdown một lượt.** Gợi ý: giữ đỉnh chạy, theo dõi tỉ lệ thấp nhất so với đỉnh.
3. **Nếu người phỏng vấn nói "alpha của bạn chỉ là momentum rủi ro cao", bạn trả lời thế nào?** Gợi ý: cho thấy tương quan với các nhân tố đã biết và phần đặc thù còn lại.
