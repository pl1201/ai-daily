---
title: "Model registry và triển khai an toàn: shadow, canary, rollback"
track: mlops
order: 2
level: intermediate
prerequisites: [mlops/experiment-tracking-and-reproducibility]
est_minutes: 9
tags: [mlops, model-registry, canary, shadow, rollback, deployment]
sources:
  - title: "MLflow Model Registry"
    url: "https://mlflow.org/docs/latest/ml/model-registry/"
    kind: official
    note: "Quản lý phiên bản và vòng đời mô hình (alias, tag, lineage)."
  - title: "Argo Rollouts documentation"
    url: "https://argo-rollouts.readthedocs.io/en/stable/"
    kind: official
    note: "Triển khai canary và blue-green trên Kubernetes với phân tích tự động."
  - title: "Retrain, Alert, or Rollback? A Three-Response Decision Framework for Production ML Under Concept Drift"
    url: "https://arxiv.org/abs/2611.02251"
    kind: paper
    published: 2026-11-01
    note: "Preprint mới, chưa bình duyệt. Theo abstract: mô hình huấn luyện lại phải qua canary hai giai đoạn trước khi thăng cấp; so sánh với 6 baseline cho thấy lợi thế phụ thuộc chi phí huấn luyện lại."
quiz:
  - q: "Shadow deployment khác canary ở điểm nào?"
    options:
      - "Shadow chạy mô hình mới song song, nhận bản sao của lưu lượng nhưng KHÔNG trả kết quả cho người dùng; canary trả kết quả thật cho một phần nhỏ người dùng"
      - "Shadow dùng GPU còn canary dùng CPU"
      - "Hai cái giống nhau"
      - "Shadow chỉ dùng cho dữ liệu huấn luyện"
    answer: 0
    explain: "Shadow cho phép so sánh đầu ra và đo độ trễ/chi phí mà không rủi ro cho người dùng; canary phơi một phần nhỏ người dùng thật với mô hình mới để đo tác động thật."
  - q: "Canary có 300 yêu cầu mới (cần tối thiểu 500) và tỉ lệ lỗi trông cao hơn. Quyết định hợp lý?"
    options:
      - "Rollback ngay vì thấy cao hơn"
      - "Tiến tới 100% vì chưa có bằng chứng xấu"
      - "Chờ thêm lưu lượng cho đến khi đủ mẫu rồi mới ra quyết định bằng kiểm định"
      - "Bỏ qua kiểm tra"
    answer: 2
    explain: "Với mẫu nhỏ, chênh lệch có thể chỉ là nhiễu. Cổng quyết định cần số mẫu tối thiểu và kiểm định thống kê; đó là kết quả 'CHỜ' trong ví dụ của bài."
  - q: "Điều kiện nào giúp rollback thật sự nhanh và an toàn?"
    options:
      - "Xóa bản cũ ngay sau khi triển khai"
      - "Giữ bản ổn định trước đó luôn sẵn sàng (cùng cấu hình và tài nguyên) để chuyển lưu lượng về tức thì"
      - "Huấn luyện lại từ đầu khi có sự cố"
      - "Chỉ rollback bằng tay vào ban ngày"
    answer: 1
    explain: "Rollback nên là một thao tác chuyển lưu lượng, không phải một lần triển khai mới. Cần giữ phiên bản trước, tương thích schema đầu vào/ra và tự động hóa bằng các cổng ở trên."
status: draft
last_verified: null
---

## Vì sao cần biết

Mô hình mới có thể tốt hơn trên bộ đánh giá nhưng tệ hơn trên lưu lượng thật: dữ liệu khác, độ trễ cao hơn, lỗi hiếm xuất hiện. Triển khai "đẩy 100% rồi hy vọng" biến mỗi lần cập nhật thành một vụ cược. Registry cho bạn biết **đang chạy phiên bản nào, từ đâu ra**, còn shadow/canary/rollback cho bạn cách thay đổi **có kiểm soát và đảo ngược được**.

## Trực giác

Ra mắt món mới ở nhà hàng: trước hết bếp nấu thử song song nhưng không dọn ra bàn (shadow), rồi mời vài bàn thử ([canary](/glossary/canary-deployment)) và theo dõi phản hồi; nếu có vấn đề, rút món về menu cũ ngay (rollback), vì menu cũ vẫn còn nguyên đó.

## Cơ chế chi tiết

**Model [registry](/glossary/model-registry)**: nơi lưu các phiên bản mô hình kèm siêu dữ liệu (lần chạy sinh ra, dữ liệu, chỉ số đánh giá, người duyệt) và **trạng thái/bí danh** như `staging`, `production`. MLflow Model Registry cung cấp phiên bản, bí danh, thẻ và dòng dõi (lineage). Mục đích là một nguồn sự thật: "production hiện là phiên bản 17, sinh từ lần chạy X, dữ liệu Y".

**Chiến lược triển khai**
- **Shadow**: bản mới nhận bản sao yêu cầu, đầu ra chỉ ghi lại để so sánh; rủi ro bằng 0 với người dùng nhưng tốn tài nguyên.
- **Canary**: chuyển dần phần trăm lưu lượng (1% → 5% → 25% → 100%), mỗi bậc qua một **cổng** dựa trên chỉ số.
- **Blue-green**: hai môi trường đầy đủ, chuyển lưu lượng một lần, giữ môi trường cũ để quay lại.

**Cổng canary** nên dựa trên: tỉ lệ lỗi, độ trễ p95/p99, chi phí, và chất lượng (đánh giá tự động trên mẫu lưu lượng). Argo Rollouts cho phép tự động hóa việc này trên Kubernetes với phân tích chỉ số và dừng/hoàn tác khi vi phạm.

**Với mô hình tự huấn luyện lại** (preprint trong Đọc thêm): mỗi mô hình huấn luyện lại phải qua canary hai giai đoạn trước khi thăng cấp, và có các đường rollback khác nhau cho lỗi dữ liệu và lỗi chất lượng; tác giả cũng cho thấy chính sách ba phản hồi (huấn luyện lại, báo động, rollback) không thắng ở mọi chi phí, mà tùy chi phí huấn luyện lại.

```mermaid
flowchart LR
  T[Lần chạy tốt nhất] --> R[(Registry:\nphiên bản N)]
  R --> S[Shadow:\nso sánh đầu ra]
  S --> C1[Canary 5%]
  C1 --> G1{Cổng:\nlỗi, độ trễ,\nchất lượng}
  G1 -->|đạt| C2[Canary 25%]
  C2 --> G2{Cổng}
  G2 -->|đạt| P[100%: alias production]
  G1 -->|không| RB[Rollback:\nchuyển về bản ổn định]
  G2 -->|không| RB
```

## Ví dụ chạy được

Thuần Python (CPU): cổng canary dùng kiểm định z hai tỉ lệ (một phía) với số mẫu tối thiểu và ngưỡng chênh lệch tuyệt đối. Ba tình huống: tương đương, tệ rõ, quá ít lưu lượng:

```python
import math, random


def two_proportion_z(err_a, n_a, err_b, n_b):
    """Kiểm định z hai tỉ lệ một phía: B có tỉ lệ lỗi cao hơn A? Trả (z, p)."""
    p_a, p_b = err_a / n_a, err_b / n_b
    p = (err_a + err_b) / (n_a + n_b)
    se = math.sqrt(p * (1 - p) * (1 / n_a + 1 / n_b))
    z = (p_b - p_a) / se if se else 0.0
    return z, 0.5 * math.erfc(z / math.sqrt(2))


def canary_decision(stable, canary, alpha=0.01, min_requests=500, max_abs_increase=0.01):
    (e_s, n_s), (e_c, n_c) = stable, canary
    if n_c < min_requests:
        return "CHỜ", f"chưa đủ mẫu ({n_c}/{min_requests})"
    z, p = two_proportion_z(e_s, n_s, e_c, n_c)
    inc = e_c / n_c - e_s / n_s
    if p < alpha and inc > 0:
        return "ROLLBACK", f"lỗi tăng {inc:+.2%}, p={p:.4f}"
    if inc > max_abs_increase:
        return "GIỮ NGUYÊN", f"lỗi tăng {inc:+.2%} vượt ngưỡng nhưng chưa đủ bằng chứng (p={p:.3f})"
    return "TIẾN TỚI", f"chênh {inc:+.2%}, p={p:.3f}"


random.seed(0)


def traffic(n, p_err):
    return sum(random.random() < p_err for _ in range(n)), n


scenarios = {
    "bản mới tương đương": (traffic(9000, 0.020), traffic(1000, 0.020)),
    "bản mới tệ rõ ràng": (traffic(9000, 0.020), traffic(1000, 0.060)),
    "ít lưu lượng canary": (traffic(9500, 0.020), traffic(300, 0.060)),
}
for name, (stable, canary) in scenarios.items():
    verdict, why = canary_decision(stable, canary)
    print(f"{name:<22} -> {verdict:<10} | {why}")
```

Kết quả khi chạy (2026-12-01):

```
bản mới tương đương    -> TIẾN TỚI   | chênh +0.43%, p=0.183
bản mới tệ rõ ràng     -> ROLLBACK   | lỗi tăng +4.56%, p=0.0000
ít lưu lượng canary    -> CHỜ        | chưa đủ mẫu (300/500)
```

Lưu ý: cổng này thử trên dữ liệu tổng hợp, và kiểm tra lặp lại nhiều lần trong khi canary chạy (nhìn dữ liệu liên tục) làm tăng dương tính giả; hệ thật nên dùng kiểm định tuần tự hoặc hiệu chỉnh. Cổng thật còn có độ trễ, chi phí và chất lượng, không chỉ tỉ lệ lỗi.

## Trong production

- **Đặt cổng bằng số, viết trước khi triển khai**: chỉ số, ngưỡng, thời gian quan sát tối thiểu, ai bị gọi khi cổng hỏng.
- **Giữ bản ổn định "ấm"**: rollback là chuyển lưu lượng chứ không dựng lại.
- **Tương thích schema**: bản mới phải nhận cùng đầu vào và trả đầu ra tương thích, nếu không rollback bất khả thi.
- **Registry là cửa duy nhất vào production**: chỉ phiên bản có bản ghi lần chạy, đánh giá và phê duyệt mới được gán alias production.
- **Giám sát chất lượng thật**, không chỉ độ trễ: nhãn đến chậm nên cần chỉ số thay thế (xem bài giám sát [drift](/glossary/data-drift)).
- **Chi phí**: shadow nhân đôi chi phí suy luận trong thời gian chạy.

## Lỗi hay gặp

1. **Canary theo thời gian mà không theo số mẫu**, quyết định khi chưa đủ dữ liệu.
2. **Chỉ theo dõi độ trễ và lỗi HTTP**, bỏ qua chất lượng đầu ra.
3. **Không có đường quay lại** vì đã xóa/ghi đè bản cũ.
4. **Canary lệch lưu lượng** (ví dụ chỉ một khu vực/loại người dùng) nên không đại diện.
5. **Nhìn dữ liệu liên tục rồi dừng khi thấy "có ý nghĩa"** mà không hiệu chỉnh.

## Câu hỏi phỏng vấn thường gặp

1. **Shadow, canary, blue-green khác nhau thế nào, khi nào dùng?** Gợi ý: rủi ro người dùng, chi phí, tốc độ quay lại.
2. **Cổng canary gồm những chỉ số nào và ra quyết định ra sao?** Gợi ý: lỗi, độ trễ, chi phí, chất lượng; số mẫu tối thiểu; kiểm định; ngưỡng thực dụng.
3. **Registry giải quyết vấn đề gì?** Gợi ý: nguồn sự thật phiên bản, lineage, phê duyệt, alias; kiểm toán và rollback.
