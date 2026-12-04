---
title: "IR sau chi phí giao dịch: vì sao làm mượt tín hiệu có thể tăng lợi nhuận thực"
domain: quant
level: intermediate
weeks: 2
status: draft
last_verified: null
outcome: "Tự giải thích vì sao IR trước chi phí đánh lừa, tự mô phỏng được điểm cân bằng giữa độ nhạy của tín hiệu và turnover, và trình bày điều đó như khi bảo vệ một alpha trong phỏng vấn."
prerequisites:
  - quant-finance/luat-co-ban-va-alpha-decay
  - quant-statistics/sharpe-va-da-kiem-dinh
paper:
  title: "Turnover-Adjusted Information Ratio"
  url: "https://arxiv.org/abs/2105.10306"
  published: 2021-05-19
  authors: "Feng Zhang, Xi Wang, Honggao Cao"
related: []
code:
  - title: "Hàm stats của thư viện alpha: Sharpe, turnover, IC"
    url: "https://github.com/pl1201/ai-daily/blob/4c58f187c400baa9c4d687e52fc0feee73768949/crawler/alpha_lab.py"
    note: "Mã của chính dự án này (thư viện alpha), đọc để thấy turnover và Sharpe được đo thế nào trên dữ liệu giả."
    questions:
      - "Turnover trong hàm `stats` được định nghĩa thế nào? Vì sao chia cho 2?"
      - "Sharpe ở đây là trước hay sau chi phí? Bạn sẽ sửa chỗ nào để trừ chi phí tỉ lệ với turnover?"
      - "Vì sao trọng số được trung hòa (trừ trung bình) và chuẩn hóa tổng |w| = 1 trước khi tính lợi nhuận?"
ladder:
  - level: 1
    question: "Luật cơ bản IR ≈ IC × căn(breadth) bỏ qua những gì khi đem vào giao dịch thật?"
    done_when: "Bạn kể được ít nhất hai thứ: biến động của IC theo thời gian và chi phí turnover."
  - level: 2
    question: "Theo tóm tắt paper, IR điều chỉnh theo turnover so với IR bỏ qua chi phí thế nào? Paper kiểm bằng những loại danh mục nào?"
    done_when: "Bạn chỉ ra đúng câu trong tóm tắt và phần mô phỏng tương ứng trong paper."
  - level: 3
    question: "Viết công thức lợi nhuận sau chi phí của một ngày từ trọng số hôm qua, hôm nay và chi phí trên mỗi đơn vị giao dịch."
    done_when: "Bạn tự viết được và khớp với mã trong lời giải mẫu."
  - level: 4
    question: "Làm mượt tín hiệu giảm turnover nhưng làm tín hiệu chậm hơn. Khi nào làm mượt hại nhiều hơn lợi?"
    done_when: "Bạn liên hệ được với bán rã của alpha và mức chi phí, và dự đoán đúng chiều thay đổi trước khi chạy mô phỏng."
  - level: 5
    question: "Bạn sẽ chọn mức làm mượt hay decay trên BRAIN thế nào mà không overfit (nhớ quy tắc 3 biến thể)?"
    done_when: "Bạn có một quy trình chọn tham số có kiểm ngoài mẫu, viết được trong 5 câu."
---

## Bản đồ

Một alpha có IR đẹp trước chi phí chưa chắc kiếm được tiền: mỗi lần danh mục đổi trọng số là một lần trả phí. Tín hiệu càng nhạy (đổi nhanh theo dữ liệu mới) thì càng bắt được dự báo ngắn hạn, nhưng turnover càng cao. Gói này đo điểm cân bằng đó bằng mô phỏng.

Lộ trình gợi ý (2 tuần, khoảng 45 phút mỗi buổi tối): tuần 1 đọc tóm tắt và phần mô hình của paper, hỏi gia sư bậc 1-3, đọc hàm `stats`; tuần 2 tự mô phỏng, so với lời giải mẫu, viết bài phân tích, hỏi bậc 4-5.

## Tự cài lại

Mô phỏng một tín hiệu có dự báo thật và phai dần (bán rã 5 ngày) trên 200 mã, 3000 ngày. Làm mượt tín hiệu bằng trung bình trượt mũ với hệ số $\lambda$, rồi đo IR năm hóa trước và sau chi phí (chi phí 0,10% giá trị giao dịch).

```python
import numpy as np


def simulate(seed=0, days=3000, assets=200, half_life=5.0, ic=0.04, cost=0.0010):
    """Trả {lambda: (IR trước phí, IR sau phí, turnover trung bình mỗi ngày)}."""
    raise NotImplementedError


if __name__ == "__main__":
    for smooth, (gross, net, turnover) in simulate().items():
        print(smooth, round(gross, 2), round(net, 2), round(turnover, 3))
```

Kết quả lời giải mẫu (`deepdives/turnover-adjusted-ir_solution.py`, dữ liệu giả):

```
làm mượt  IR trước phí  IR sau phí  turnover/ngày
  0.00         9.02       -0.19      0.509
  0.50         8.53        3.12      0.301
  0.70         8.00        4.04      0.220
  0.80         7.47        4.32      0.175
  0.90         6.40        4.21      0.120
  0.95         5.13        3.60      0.084
```

Không làm mượt cho IR trước phí cao nhất nhưng **sau phí gần bằng 0**; làm mượt vừa phải ($\lambda = 0{,}8$) cho IR sau phí cao nhất. Con số IR rất lớn vì giả định lý tưởng (200 mã độc lập, tín hiệu thật rõ ràng); chỉ chiều thay đổi là đáng tin, độ lớn thì không.

## Gợi ý viết bài

Trình bày như khi bảo vệ alpha trong phỏng vấn: bảng trên, một câu kết luận, giải thích vì sao điểm tối ưu nằm ở giữa, và một giới hạn (ví dụ: chi phí thật không tuyến tính theo khối lượng giao dịch).
