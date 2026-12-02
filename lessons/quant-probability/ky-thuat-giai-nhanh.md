---
title: "Giải nhanh xác suất phỏng vấn: đối xứng, biến chỉ thị, điều kiện hóa, đệ quy"
track: quant-probability
order: 1
level: intermediate
prerequisites: []
est_minutes: 9
tags: [probability, interview, indicator, conditioning, monte-carlo]
sources:
  - title: "NumPy: numpy.random.Generator"
    url: "https://numpy.org/doc/stable/reference/random/generator.html"
    kind: official
quiz:
  - q: "Tung 3 đồng xu cân đối độc lập. Kỳ vọng số cặp đồng xu cho cùng một mặt (3 cặp có thể)?"
    options:
      - "1"
      - "1,5"
      - "2"
      - "0,75"
    answer: 1
    explain: "Có 3 cặp, mỗi cặp cùng mặt với xác suất 1/2 nên kỳ vọng là 3 × 1/2 = 1,5. Biến chỉ thị cho từng cặp rồi cộng kỳ vọng, không cần xét phụ thuộc giữa các cặp."
  - q: "Tung đồng xu cân đối liên tục. Xác suất dãy HH xuất hiện trước dãy TH?"
    options:
      - "1/2"
      - "1/4"
      - "1/3"
      - "3/4"
    answer: 1
    explain: "HH chỉ thắng nếu hai lần tung đầu là HH (xác suất 1/4). Nếu có T trước khi đủ HH thì lần H kế tiếp sau T tạo TH ngay, nên TH thắng với xác suất 3/4."
  - q: "Vì sao kỹ thuật biến chỉ thị tính được kỳ vọng ngay cả khi các biến cố phụ thuộc nhau?"
    options:
      - "Vì kỳ vọng của một tổng luôn bằng tổng các kỳ vọng, không cần độc lập"
      - "Vì mọi biến chỉ thị đều độc lập"
      - "Vì phương sai luôn bằng 0"
      - "Vì chỉ áp dụng cho biến liên tục"
    answer: 0
    explain: "Tính tuyến tính của kỳ vọng đúng với mọi biến ngẫu nhiên. Độc lập chỉ cần khi tính phương sai của tổng, không cần khi tính kỳ vọng."
status: draft
last_verified: null
---

## Vì sao cần biết

Bài test xác suất có giờ và vòng phỏng vấn quant hiếm khi cần tích phân dài. Chúng thưởng cho người nhìn ra *cấu trúc*: một đối xứng làm phép tính biến mất, một biến chỉ thị biến bài toán đếm thành phép cộng. Bốn kỹ thuật dưới đây giải được phần lớn bài trong kho [bài xác suất](/quant/problem) của dự án; học kỹ thuật rồi mới làm bài thì nhớ lâu hơn học thuộc đáp án.

## Trực giác

- **Đối xứng**: nếu hai đối tượng có vai trò như nhau, xác suất "A đứng trước B" là 1/2 mà không cần tính gì.
- **Biến chỉ thị**: đại lượng đếm (số cặp trùng, số đỉnh mới, số mặt khác nhau) là tổng của nhiều biến 0/1; kỳ vọng của tổng là tổng xác suất.
- **Điều kiện hóa**: chọn một sự kiện đầu tiên (kết quả lần tung đầu, bước đi đầu) để bài toán tự rút gọn về chính nó.
- **Đệ quy**: đặt $E_k$ cho từng trạng thái và viết phương trình theo bước đầu tiên; hệ nhỏ giải tay được.

## Cơ chế chi tiết

**1. Biến chỉ thị.** Với $X=\sum_i I_i$ ta có $E[X]=\sum_i P(I_i=1)$, *không cần độc lập*. Ví dụ 30 người, 365 ngày: số cặp trùng ngày sinh có kỳ vọng $\binom{30}{2}/365\approx1{,}19$ (xem bài [cặp trùng ngày sinh](/quant/problem/cap-trung-sinh-nhat)). Số đỉnh mới trong $n$ phiên có kỳ vọng $H_n=1+\tfrac12+\dots+\tfrac1n$ vì phiên $k$ là đỉnh mới với xác suất $1/k$.

**2. Điều kiện hóa ở bước đầu.** Muốn biết HH hay TH xuất hiện trước: nếu hai lần tung đầu là HH thì HH thắng; nếu không, chắc chắn sẽ có một T rồi một H, và TH xuất hiện không muộn hơn HH. Vậy $P(\text{HH trước TH})=\tfrac14$. Với các mẫu dài hơn dùng công thức Conway (xem bài [HHT trước THH](/quant/problem/hht-truoc-thh)).

**3. Đệ quy.** Chờ 3 lần ngửa liên tiếp: gọi $E_k$ là kỳ vọng khi đang có $k$ lần ngửa liên tiếp, $E_k=1+\tfrac12E_{k+1}+\tfrac12E_0$, $E_3=0$. Giải ra $E_0=2^{4}-2=14$; tổng quát $2^{n+1}-2$.

**4. Bù và đối xứng.** "Ít nhất một" thường dễ tính qua biến cố bù; "ai đứng trước" thường là 1/2 hoặc $1/k$ theo đối xứng.

## Ví dụ chạy được

Kiểm tra bốn kết quả bằng mô phỏng Monte Carlo (cần numpy). Đây cũng là cách dự án kiểm chứng mọi bài xác suất: lệch quá 4 sai số chuẩn thì CI báo lỗi.

```python
import numpy as np

rng = np.random.default_rng(7)
N = 200_000

# 1) Biến chỉ thị: kỳ vọng số cặp trùng ngày sinh của 30 người = C(30,2)/365
days = rng.integers(0, 365, (N, 30))
pairs = sum((days[:, i] == days[:, j]).astype(int) for i in range(30) for j in range(i + 1, 30))
print(f"cặp trùng ngày sinh: mô phỏng {pairs.mean():.3f}, lý thuyết {435 / 365:.3f}")

# 2) Đối xứng: P(đỉnh mới ở phiên 10) = 1/10, kỳ vọng số đỉnh mới trong 10 phiên = H_10
x = rng.random((N, 10))
records = 1 + (x[:, 1:] >= np.maximum.accumulate(x, axis=1)[:, 1:]).sum(axis=1)
print(
    f"số đỉnh mới trong 10 phiên: mô phỏng {records.mean():.3f}, lý thuyết {sum(1 / k for k in range(1, 11)):.3f}"
)

# 3) Điều kiện hóa ở lần tung đầu: HH chỉ thắng nếu hai lần đầu là HH, còn lại TH xuất hiện trước, nên P(HH trước TH) = 1/4
flips = rng.integers(0, 2, (N, 60))
hh = (flips[:, :-1] == 1) & (flips[:, 1:] == 1)
th = (flips[:, :-1] == 0) & (flips[:, 1:] == 1)
first_hh = np.where(hh.any(axis=1), hh.argmax(axis=1), 10**6)
first_th = np.where(th.any(axis=1), th.argmax(axis=1), 10**6)
print(f"HH trước TH: mô phỏng {np.mean(first_hh < first_th):.3f}, lý thuyết 0.250")

# 4) Đệ quy: kỳ vọng số lần tung để có 3 lần ngửa liên tiếp = 2^4 - 2 = 14
run = np.zeros(N, dtype=int)
steps = np.zeros(N)
active = np.arange(N)
while active.size:
    heads = rng.random(active.size) < 0.5
    run[active] = np.where(heads, run[active] + 1, 0)
    steps[active] += 1
    active = active[run[active] < 3]
print(f"3 lần ngửa liên tiếp: mô phỏng {steps.mean():.2f}, lý thuyết 14.00")
```

Kết quả khi chạy (2026-12-02):

```
cặp trùng ngày sinh: mô phỏng 1.192, lý thuyết 1.192
số đỉnh mới trong 10 phiên: mô phỏng 2.927, lý thuyết 2.929
HH trước TH: mô phỏng 0.251, lý thuyết 0.250
3 lần ngửa liên tiếp: mô phỏng 14.01, lý thuyết 14.00
```

Cả bốn khớp lý thuyết trong sai số mô phỏng. Con số 0,25 cho "HH trước TH" khác với trực giác "đều nhau 1/2": đồng xu cân đối nhưng các *mẫu* thì không công bằng với nhau.

## Trong production

Trong công việc quant bạn ít gặp đồng xu, nhưng gặp đúng các cấu trúc này: số lần tín hiệu chạm ngưỡng trong một cửa sổ (biến chỉ thị), thời gian chờ tới lần vượt ngưỡng đầu tiên (đệ quy), xác suất một chiến lược chạm mức dừng lỗ trước mức chốt lời (điều kiện hóa). Luôn kiểm đáp án bằng một mô phỏng ngắn trước khi tin vào công thức; nó rẻ hơn một lần nói sai trước người phỏng vấn.

## Lỗi hay gặp

1. Nhân xác suất của các biến cố phụ thuộc như thể độc lập.
2. Dùng biến chỉ thị nhưng quên rằng *phương sai* thì cần xét tương quan giữa các chỉ thị.
3. Điều kiện hóa sai: quên rằng sau mỗi nhánh quá trình có thể "khởi động lại" hoặc không.
4. Tin trực giác về các mẫu trong dãy tung xu (HH, HT, TH, TT không đều nhau về thời gian chờ).
5. Làm tròn sớm: đáp án phỏng vấn thường mong phân số.

## Câu hỏi phỏng vấn thường gặp

1. **Kỳ vọng số cặp đảo thứ tự trong một hoán vị ngẫu nhiên của $n$ phần tử?** Gợi ý: biến chỉ thị cho từng cặp, mỗi cặp đảo với xác suất 1/2, đáp án $\binom n2/2$.
2. **Chờ bao nhiêu lần tung để thấy 5 lần ngửa liên tiếp?** Gợi ý: đệ quy theo độ dài chuỗi ngửa, $2^6-2=62$.
3. **Trong 6 phiên, xác suất phiên cuối là đỉnh mới nhưng phiên 5 thì không?** Gợi ý: các biến cố "đỉnh mới" độc lập, $\tfrac16\cdot\tfrac45$.
