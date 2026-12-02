---
title: "Luật cơ bản của quản lý chủ động và alpha decay: IR, IC, breadth, turnover"
track: quant-finance
order: 1
level: intermediate
prerequisites: []
est_minutes: 10
tags: [quant-finance, information-ratio, fundamental-law, alpha-decay, turnover]
sources:
  - title: "NumPy: numpy.random.Generator.standard_normal"
    url: "https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.standard_normal.html"
    kind: official
  - title: "Turnover-Adjusted Information Ratio"
    url: "https://arxiv.org/abs/2105.10306"
    kind: paper
    published: 2021-05-19
    note: "q-fin.PM; mở rộng luật cơ bản cho biến động của IC và chi phí turnover."
quiz:
  - q: "Theo luật cơ bản, giữ nguyên IC, nếu số bet độc lập mỗi năm tăng gấp 4 lần thì IR thay đổi thế nào?"
    options:
      - "Tăng 4 lần"
      - "Tăng 2 lần"
      - "Không đổi"
      - "Giảm 2 lần"
    answer: 1
    explain: "IR ≈ IC × √breadth. Breadth tăng 4 lần thì √4 = 2 nên IR tăng 2 lần. Đây là lý do đa dạng hóa nhiều bet độc lập hiệu quả hơn tăng nhẹ độ chính xác của từng bet."
  - q: "Một alpha có IC bán rã (giảm một nửa) sau 5 ngày. Nắm giữ càng lâu thì IC trung bình của giai đoạn nắm giữ thay đổi thế nào, và điều đó gợi ý gì?"
    options:
      - "Giảm dần; alpha nhanh phai cần giao dịch thường xuyên hơn nhưng phải trả chi phí turnover"
      - "Không đổi"
      - "Tăng dần"
      - "Luôn bằng 0"
    answer: 0
    explain: "Mô phỏng trong bài: nắm giữ 1 ngày IC trung bình là 1,000, 10 ngày là 0,579, 20 ngày là 0,362. Giao dịch nhiều thì giữ IC cao nhưng chịu chi phí; phải cân bằng."
  - q: "Paper Turnover-Adjusted Information Ratio kết luận gì về IR khi tính đến chi phí turnover, theo tóm tắt?"
    options:
      - "IR điều chỉnh turnover luôn thấp hơn IR bỏ qua chi phí"
      - "IR luôn tăng"
      - "Không liên quan"
      - "Chỉ đúng với danh mục dài hạn"
    answer: 0
    explain: "Theo tóm tắt paper (preprint), IR đã trừ ảnh hưởng chi phí turnover luôn thấp hơn IR bỏ qua nó, và hạn chế turnover có thể cải thiện IR."
status: draft
last_verified: null
---

## Vì sao cần biết

Một câu phỏng vấn kinh điển: "Hai nhà đầu tư, một người dự đoán rất chính xác 10 cổ phiếu, người kia dự đoán kém chính xác hơn một chút nhưng trên 1000 cổ phiếu. Ai có IR cao hơn?" Luật cơ bản của quản lý chủ động cho khung để trả lời, và alpha decay cho biết vì sao một ý tưởng đẹp trong backtest có thể kém khi giao dịch thật.

## Trực giác

Tín hiệu tốt có hai chiều: *chính xác đến đâu* (IC, tương quan giữa dự đoán và kết quả) và *dùng được bao nhiêu lần độc lập* (breadth). IR (information ratio) tăng theo cả hai, nhưng với breadth chỉ theo căn bậc hai: gấp 4 lần số bet độc lập mới nhân đôi IR.

## Cơ chế chi tiết

**Luật cơ bản (dạng đơn giản).** $IR \approx IC\times\sqrt{\text{breadth}}$, với breadth là số quyết định *độc lập* mỗi năm. Dạng mở rộng thêm hệ số chuyển đổi (transfer coefficient, TC): $IR\approx IC\times TC\times\sqrt N$, TC đo danh mục thật phản ánh trung thực tín hiệu đến đâu khi có ràng buộc. Hai dạng này được các paper q-fin trình bày lại; breadth thật khó đo vì các bet thường tương quan.

**Turnover và chi phí.** Giao dịch nhiều làm breadth hiệu dụng tăng nhưng tốn chi phí; theo tóm tắt paper 2105.10306 (preprint), IR đã tính biến động của IC và chi phí turnover luôn thấp hơn IR bỏ qua chúng.

**Alpha decay.** Tín hiệu mất dần sức dự báo theo thời gian (vì thông tin được giá phản ánh, hoặc có nhiều người cùng khai thác). Bài này dùng mô hình *giả định* để minh họa: IC giảm theo hàm mũ với bán rã $h$. Đây là mô hình sư phạm, không phải kết quả thực nghiệm.

## Ví dụ chạy được

Mô phỏng danh mục cắt ngang: mỗi ngày $N$ mã độc lập, tín hiệu $s\sim N(0,1)$, lợi nhuận $r=IC\cdot s+\sqrt{1-IC^2}\,e$, trọng số tỉ lệ với $s$. So sánh IR mô phỏng (10 năm) với $IC\sqrt{N\cdot 252}$; phần dưới tính IC trung bình khi nắm giữ $k$ ngày với bán rã 5 ngày.

```python
import numpy as np

rng = np.random.default_rng(3)


# Luật cơ bản: IR ≈ IC * sqrt(breadth). Mỗi ngày N cổ phiếu độc lập, tín hiệu s_i ~ N(0,1),
# lợi nhuận r_i = IC * s_i + sqrt(1 - IC^2) * e_i, danh mục trọng số tỉ lệ với tín hiệu.
def annual_ir(ic, n_assets, days=2520):
    s = rng.standard_normal((days, n_assets))
    r = ic * s + np.sqrt(1 - ic**2) * rng.standard_normal((days, n_assets))
    pnl = (s * r).sum(axis=1) / np.sqrt(n_assets)  # trọng số s/sqrt(N): độ biến động danh mục ≈ 1
    return pnl.mean() / pnl.std(ddof=1) * np.sqrt(252)


print("IC    số mã   IR mô phỏng   IC*sqrt(số mã*252)")
for ic, n in ((0.02, 100), (0.02, 400), (0.04, 100), (0.01, 1600)):
    print(f"{ic:.2f}  {n:>6}  {annual_ir(ic, n):>11.2f}  {ic * np.sqrt(n * 252):>17.2f}")

# Alpha decay: IC giảm theo hàm mũ với bán rã h ngày; nắm giữ k ngày thì IC trung bình trong k ngày đó là gì?
h = 5
print("\nBán rã 5 ngày: IC trung bình khi nắm giữ k ngày (tính theo IC ngày đầu = 1)")
for k in (1, 2, 5, 10, 20):
    ic = np.exp(-np.log(2) / h * np.arange(k)).mean()
    print(f"nắm giữ {k:>2} ngày: {ic:.3f}")
```

Kết quả khi chạy (2026-12-02):

```
IC    số mã   IR mô phỏng   IC*sqrt(số mã*252)
0.02     100         3.42               3.17
0.02     400         6.42               6.35
0.04     100         6.59               6.35
0.01    1600         6.28               6.35

Bán rã 5 ngày: IC trung bình khi nắm giữ k ngày (tính theo IC ngày đầu = 1)
nắm giữ  1 ngày: 1.000
nắm giữ  2 ngày: 0.935
nắm giữ  5 ngày: 0.773
nắm giữ 10 ngày: 0.579
nắm giữ 20 ngày: 0.362
```

IR mô phỏng bám sát $IC\sqrt{N\cdot252}$ (dòng đầu lệch 3,42 so với 3,17 vì Sharpe đo từ 10 năm có sai số chuẩn cỡ 0,3 hoặc hơn khi Sharpe cao). Ba dòng sau cho thấy $IC=0{,}01$ với 1600 mã cho IR gần như $IC=0{,}04$ với 100 mã: breadth bù cho độ chính xác. Con số IR lớn là do giả định lý tưởng (độc lập hoàn toàn, không chi phí, giao dịch hằng ngày); đừng so với thực tế.

## Trong production

- **Đo breadth hiệu dụng**, đừng đếm số mã: các mã cùng ngành, cùng nhân tố tương quan nên breadth nhỏ hơn nhiều.
- **Chọn chu kỳ nắm giữ theo bán rã**: tín hiệu phai nhanh cần nắm giữ ngắn, nhưng phải kiểm chi phí; đo IC theo độ trễ (lag) để biết bán rã thật.
- **Neutralize** (loại phơi nhiễm ngành, thị trường) để IC đo được là phần *đặc thù*, không phải phơi nhiễm chung.
- **Theo dõi alpha decay sau khi ra mắt**: so IC thực tế với kỳ vọng backtest.

## Lỗi hay gặp

1. Đếm breadth bằng số mã thay vì số bet độc lập.
2. Bỏ qua chi phí giao dịch khi so sánh các chu kỳ nắm giữ.
3. Coi mô hình bán rã mũ là sự thật thay vì giả định để tính nhanh.
4. Tăng IC trong mẫu bằng cách thêm tham số rồi tưởng IR thật tăng (overfitting).
5. Quên rằng luật cơ bản là xấp xỉ với giả định (độc lập, danh mục tối ưu theo tín hiệu).

## Câu hỏi phỏng vấn thường gặp

1. **Hai chiến lược cùng IR, một ít bet chính xác, một nhiều bet kém chính xác hơn. Khác nhau ở đâu khi đưa vào thực tế?** Gợi ý: sức chứa vốn, chi phí, độ ổn định, tương quan giữa các bet.
2. **IR 0,5 sau chi phí có đáng kể không?** Gợi ý: so với SE của IR từ dữ liệu có sẵn, xem bài thống kê.
3. **Làm sao ước lượng bán rã alpha từ dữ liệu?** Gợi ý: IC theo từng độ trễ, hoặc hồi quy lợi nhuận tương lai theo nhiều chân trời.
