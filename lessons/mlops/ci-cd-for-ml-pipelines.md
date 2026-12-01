---
title: "CI/CD cho ML: kiểm thử dữ liệu và cổng chất lượng mô hình"
track: mlops
order: 4
level: intermediate
prerequisites: [evaluation-stats/confidence-intervals-for-evals]
est_minutes: 9
tags: [mlops, ci-cd, testing, data-validation, quality-gate, github-actions]
sources:
  - title: "GitHub Actions documentation"
    url: "https://docs.github.com/en/actions"
    kind: official
  - title: "DVC documentation"
    url: "https://dvc.org/doc"
    kind: official
    note: "Pipeline có thể tái lập và phiên bản hóa dữ liệu, dùng được trong CI."
  - title: "CTML: A Comprehensive Framework for Continuous Testing in Machine Learning Operations"
    url: "https://arxiv.org/abs/2610.12515"
    kind: paper
    published: 2026-10-07
    note: "Preprint mới, chưa bình duyệt. Theo abstract: đề xuất kiểm thử liên tục theo bốn mảng: chất lượng dữ liệu, phát hiện drift, chất lượng mô hình, kiểm chứng pipeline."
quiz:
  - q: "Điểm khác chính giữa CI cho phần mềm thường và CI cho ML là gì?"
    options:
      - "ML không cần kiểm thử"
      - "Ngoài mã, cần kiểm thử dữ liệu và chất lượng mô hình; hệ thống có thể sai ngay cả khi mã không đổi vì dữ liệu đổi"
      - "ML chỉ cần kiểm thử thủ công"
      - "CI cho ML không dùng cổng"
    answer: 1
    explain: "Theo CTML: hệ ML thất bại theo cách đặc thù do phụ thuộc dữ liệu (drift dữ liệu, drift khái niệm, suy giảm hiệu năng) nên kiểm thử phải phủ dữ liệu, drift, mô hình và pipeline."
  - q: "Cổng chất lượng so mô hình mới với baseline bằng cận dưới khoảng tin cậy thay vì điểm trung bình để làm gì?"
    options:
      - "Để dễ qua cổng hơn"
      - "Để mô hình mới không qua cổng chỉ nhờ may mắn trên tập kiểm tra nhỏ"
      - "Để tăng tốc CI"
      - "Để tránh dùng dữ liệu"
    answer: 1
    explain: "Trong ví dụ, mô hình B đạt 0,91 trên 100 mẫu nhưng cận dưới Wilson 0,838 dưới ngưỡng, nên bị chặn; mô hình A đạt 0,925 trên 1000 mẫu có cận dưới 0,907 và qua."
  - q: "Thứ tự hợp lý của các cổng trong pipeline CI cho ML?"
    options:
      - "Triển khai, rồi kiểm thử"
      - "Kiểm tra mã/lint, kiểm tra schema dữ liệu, huấn luyện/đánh giá, cổng chất lượng, rồi mới đăng ký/triển khai"
      - "Chỉ chạy đánh giá"
      - "Huấn luyện, rồi kiểm tra dữ liệu"
    answer: 1
    explain: "Cổng rẻ và nhanh đặt trước (lint, schema) để thất bại sớm, cổng đắt (huấn luyện, đánh giá) đặt sau; triển khai chỉ khi mọi cổng đạt."
status: draft
last_verified: null
---

## Vì sao cần biết

Trong ML, một lần cập nhật có thể làm hỏng hệ thống mà **không có dòng mã nào đổi**: dữ liệu mới có cột bị thiếu, nhãn bị lệch, hoặc mô hình mới giỏi trung bình nhưng tệ ở một nhóm. CI/CD cho ML mở rộng CI quen thuộc để kiểm thử cả **dữ liệu** và **chất lượng mô hình**, biến "có vẻ ổn" thành cổng tự động có ngưỡng rõ ràng.

## Trực giác

Dây chuyền nhà máy có trạm kiểm tra nguyên liệu (dữ liệu), trạm kiểm tra sản phẩm (mô hình) và trạm xuất xưởng (triển khai). Sản phẩm chỉ đi tiếp khi qua trạm trước; trạm rẻ đặt trước để loại sớm.

## Cơ chế chi tiết

CTML đề xuất kiểm thử liên tục bao bốn mảng: **chất lượng dữ liệu, phát hiện [drift](/glossary/data-drift), chất lượng mô hình, kiểm chứng pipeline**, với các thành phần Test Registry, Test Runner, Result Store và Integration Layer gắn vào CI/CD. Chuyển thành các cổng cụ thể:

1. **Kiểm tra mã**: lint, kiểm thử đơn vị cho tiền xử lý và chỉ số (chạy trên GitHub Actions hoặc tương đương).
2. **Cổng dữ liệu**: schema (cột, kiểu, miền giá trị), trùng lặp, tỉ lệ thiếu, phân phối so tham chiếu.
3. **Huấn luyện và đánh giá** trên bộ kiểm tra cố định (có phiên bản), theo slice quan trọng.
4. **Cổng chất lượng**: so với baseline bằng cận dưới khoảng tin cậy, không bằng điểm trung bình (bài thống kê).
5. **Kiểm thử tích hợp**: mô hình chạy được trong dịch vụ thật, độ trễ và định dạng đầu ra đúng.
6. **Đăng ký** vào [registry](/glossary/model-registry) với bản ghi lần chạy; triển khai theo [canary](/glossary/canary-deployment) (bài trước).

```mermaid
flowchart LR
  PR[Pull request] --> L[Lint + unit test]
  L --> D[Cổng dữ liệu:\nschema, thiếu, trùng, phân phối]
  D --> T[Huấn luyện + đánh giá\ndữ liệu/bộ kiểm tra có phiên bản]
  T --> Q[Cổng chất lượng:\ncận dưới CI >= baseline - biên]
  Q --> I[Kiểm thử tích hợp:\nđộ trễ, định dạng]
  I --> R[(Registry)]
  R --> CD[Canary → production]
  D -.thất bại.-> X[Chặn + báo]
  Q -.thất bại.-> X
```

**Chi phí.** Huấn luyện đầy đủ trong CI thường quá đắt; dùng mẫu nhỏ/đường dẫn "smoke" cho mỗi PR, huấn luyện đầy đủ theo lịch hoặc khi dữ liệu/mã tiền xử lý đổi. DVC giúp tái lập pipeline và chỉ chạy lại các bước có đầu vào đổi.

## Ví dụ chạy được

Thuần Python (CPU): hai cổng. Cổng 1 kiểm tra schema/giá trị dữ liệu. Cổng 2 so mô hình mới với baseline 0,90 bằng cận dưới Wilson 95% (cho phép giảm tối đa 0,01):

```python
import math

REQUIRED_COLUMNS = {"id": int, "text": str, "label": int}


def validate_data(rows):
    errors = []
    for i, row in enumerate(rows):
        for col, typ in REQUIRED_COLUMNS.items():
            if col not in row:
                errors.append(f"dòng {i}: thiếu cột {col}")
            elif not isinstance(row[col], typ):
                errors.append(f"dòng {i}: cột {col} sai kiểu")
        if row.get("label") not in (0, 1):
            errors.append(f"dòng {i}: label ngoài {{0,1}}")
    ids = [r.get("id") for r in rows]
    if len(ids) != len(set(ids)):
        errors.append("id bị trùng")
    return errors


def wilson_lower(correct, n, z=1.96):
    p = correct / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return centre - half


def quality_gate(correct, n, baseline_acc, min_margin=-0.01):
    lower = wilson_lower(correct, n)
    ok = lower >= baseline_acc + min_margin
    return (
        ok,
        f"độ chính xác {correct / n:.3f}, cận dưới Wilson {lower:.3f}, ngưỡng {baseline_acc + min_margin:.3f}",
    )


good = [{"id": 1, "text": "a", "label": 0}, {"id": 2, "text": "b", "label": 1}]
bad = [{"id": 1, "text": "a", "label": 2}, {"id": 1, "text": 5}]
print("dữ liệu tốt :", validate_data(good) or "OK")
print("dữ liệu xấu :", validate_data(bad))
for name, correct, n in (
    ("mô hình A (n=1000)", 925, 1000),
    ("mô hình B (n=100) ", 91, 100),
    ("mô hình C (n=1000)", 860, 1000),
):
    ok, msg = quality_gate(correct, n, baseline_acc=0.90)
    print(f"{name}: {'ĐẠT ' if ok else 'CHẶN'} | {msg}")
```

Kết quả khi chạy (2026-12-01):

```
dữ liệu tốt : OK
dữ liệu xấu : ['dòng 0: label ngoài {0,1}', 'dòng 1: cột text sai kiểu', 'dòng 1: thiếu cột label', 'dòng 1: label ngoài {0,1}', 'id bị trùng']
mô hình A (n=1000): ĐẠT  | độ chính xác 0.925, cận dưới Wilson 0.907, ngưỡng 0.890
mô hình B (n=100) : CHẶN | độ chính xác 0.910, cận dưới Wilson 0.838, ngưỡng 0.890
mô hình C (n=1000): CHẶN | độ chính xác 0.860, cận dưới Wilson 0.837, ngưỡng 0.890
```

Mô hình B có độ chính xác điểm cao hơn baseline nhưng bị chặn vì bộ kiểm tra chỉ 100 mẫu: bằng chứng chưa đủ. Để chạy trong CI, bọc hai hàm này thành script thoát với mã khác 0 khi cổng hỏng; GitHub Actions sẽ đánh dấu bước thất bại và chặn merge/đăng ký.

## Trong production

- **Cổng bằng số, đặt trong mã** (có phiên bản): ngưỡng, bộ kiểm tra, slice; đổi ngưỡng phải qua review.
- **Bộ kiểm tra cố định và giữ kín** (bài thiết kế bộ đánh giá); cập nhật có chủ đích, kèm ghi chú.
- **Kiểm thử slice**: một mô hình có thể tăng trung bình mà tệ ở nhóm quan trọng; cổng theo slice.
- **Tách CI nhanh và CI đầy đủ**: smoke test mỗi PR; huấn luyện/đánh giá đầy đủ theo lịch hoặc khi đổi dữ liệu.
- **Lưu kết quả cổng** (Result Store) để xem xu hướng và gỡ lỗi.
- **Bảo mật**: không đặt khóa trong repo; dùng secrets của nền tảng CI (xem bài CI/CD ở track DevOps).

## Lỗi hay gặp

1. **CI chỉ chạy kiểm thử mã**, bỏ qua dữ liệu và chất lượng mô hình.
2. **Cổng dựa trên điểm trung bình** trên tập nhỏ nên qua/chặn ngẫu nhiên.
3. **Bộ kiểm tra bị đổi cùng lúc với mô hình** nên không so sánh được.
4. **Huấn luyện đầy đủ ở mỗi commit**, CI chậm và đắt rồi bị tắt.
5. **Cổng không có người chịu trách nhiệm** khi hỏng.

## Câu hỏi phỏng vấn thường gặp

1. **CI/CD cho ML khác CI/CD phần mềm thế nào?** Gợi ý: thêm dữ liệu, drift, chất lượng mô hình; hệ thống đổi khi dữ liệu đổi.
2. **Thiết kế cổng chất lượng ra sao để tránh qua nhờ may mắn?** Gợi ý: cận dưới khoảng tin cậy, kích thước bộ kiểm tra, slice, ghép cặp với baseline.
3. **Làm sao giữ CI nhanh?** Gợi ý: cổng rẻ trước, smoke test, cache/DVC, huấn luyện đầy đủ theo lịch.
