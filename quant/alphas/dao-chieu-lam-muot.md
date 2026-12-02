---
title: Đảo chiều làm mượt bằng decay
family: reversal
expression: decay_linear(-rank(delta(close, 5) / delay(close, 5)), 5)
horizon: ngắn (vài ngày)
data_category: Giá - khối lượng
status: draft
variants:
- expression: decay_linear(-rank(delta(close, 5) / delay(close, 5)), 3)
  note: 'Làm mượt nhẹ hơn (3 ngày): giữ nhiều phản ứng nhanh, turnover giảm ít.'
- expression: decay_linear(-rank(delta(close, 5) / delay(close, 5)), 10)
  note: 'Làm mượt mạnh hơn (10 ngày): turnover thấp hơn, tín hiệu chậm hơn.'
references:
- title: Grinold, R.C. và Kahn, R.N. (2000), "Active Portfolio Management", McGraw-Hill
  note: Sách giáo trình về quản lý chủ động (IC, breadth). Chưa tự đọc; dẫn làm tài liệu đọc thêm.
---

## Ý tưởng kinh tế

Cùng ý tưởng đảo chiều 5 ngày, nhưng thay vì dùng tín hiệu của riêng hôm nay, ta lấy trung bình có trọng số giảm dần của 5 ngày gần nhất. Mục đích không phải tìm thêm tín hiệu mà là **giảm turnover**: tín hiệu thay đổi từ từ nên danh mục ít phải đổi.

Đây là một kỹ thuật chung: khi alpha đẹp trước chi phí mà turnover quá cao, làm mượt (decay) thường là bước đầu tiên, đổi lại tín hiệu phản ứng chậm hơn và có thể yếu đi.

## Giải nghĩa biểu thức

- Phần trong `decay_linear(...)` là đúng alpha `dao-chieu-5-ngay`.
- `decay_linear(x, 5)`: trung bình 5 ngày với trọng số 5, 4, 3, 2, 1 (hôm nay nặng nhất), chuẩn hóa tổng bằng 1.
- Kết quả: mỗi ngày chỉ một phần tín hiệu thay mới, nên trọng số danh mục thay đổi chậm hơn.

## Khi nào hỏng

- Làm mượt quá tay làm tín hiệu trễ: khi hiệu ứng đảo chiều chỉ kéo dài 1-2 ngày, bạn bỏ lỡ phần lớn nó.
- Decay không tạo thêm tín hiệu; nếu alpha gốc không có lợi thế thì bản làm mượt cũng không có.
- Dễ biến thành "biến thể thứ 4": đừng thử cả decay 3, 5, 7, 10 rồi chọn cái đẹp nhất (xem quy tắc 3 biến thể).
