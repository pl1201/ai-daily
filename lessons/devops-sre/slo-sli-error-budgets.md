---
title: "SLI, SLO và ngân sách lỗi: cảnh báo theo tốc độ đốt ngân sách"
track: devops-sre
order: 4
level: intermediate
prerequisites: []
est_minutes: 9
tags: [sre, slo, sli, error-budget, burn-rate, alerting]
sources:
  - title: "Google SRE Workbook: Alerting on SLOs"
    url: "https://sre.google/workbook/alerting-on-slos/"
    kind: official
    note: "Nguồn của bảng burn rate (14,4 / 6 / 1) dùng trong bài."
  - title: "Google SRE Book: Service Level Objectives"
    url: "https://sre.google/sre-book/service-level-objectives/"
    kind: official
quiz:
  - q: "SLO 99,9% trong cửa sổ 30 ngày cho ngân sách lỗi khoảng bao nhiêu thời gian ngừng hoạt động?"
    options:
      - "Khoảng 4,3 phút"
      - "Khoảng 43,2 phút"
      - "Khoảng 7,2 giờ"
      - "Khoảng 3 ngày"
    answer: 1
    explain: "0,1% của 30 ngày × 24 giờ × 60 phút = 43,2 phút."
  - q: "Burn rate bằng 1 nghĩa là gì?"
    options:
      - "Đang đốt ngân sách nhanh gấp đôi"
      - "Đang tiêu ngân sách đúng tốc độ để hết vào cuối cửa sổ SLO"
      - "Không có lỗi nào"
      - "Đã hết ngân sách"
    answer: 1
    explain: "SRE Workbook: burn rate 1 nghĩa là tiêu ngân sách ở tốc độ để còn đúng 0 vào cuối cửa sổ SLO. Burn rate 14,4 trong 1 giờ tiêu 2% ngân sách tháng."
  - q: "Vì sao cảnh báo theo burn rate thường dùng hai cửa sổ (dài và ngắn) và yêu cầu cả hai vượt ngưỡng?"
    options:
      - "Để tăng số lượng cảnh báo"
      - "Cửa sổ dài tránh nhiễu thoáng qua, cửa sổ ngắn bảo đảm cảnh báo tắt nhanh khi sự cố đã hết, tránh còn 'page' sau khi đã khắc phục"
      - "Để tiết kiệm bộ nhớ"
      - "Vì chỉ có hai loại lỗi"
    answer: 1
    explain: "Trong ví dụ của bài: sự cố đã qua (cửa sổ 1 giờ vẫn cao nhưng 5 phút về thấp) không cảnh báo nhờ điều kiện cửa sổ ngắn; sự cố đang xảy ra thì kích hoạt cả ba luật."
status: draft
last_verified: null
---

## Vì sao cần biết

"Dịch vụ phải luôn chạy" là mục tiêu không thể đo và không thể đạt. [SLO](/glossary/slo) biến nó thành thỏa thuận có số: "99,9% yêu cầu thành công trong 30 ngày". Phần thưởng là **[ngân sách lỗi](/glossary/error-budget)**: một lượng thất bại được phép, cho phép bạn cân giữa tốc độ ra tính năng và độ ổn định, và là cơ sở để cảnh báo sao cho gọi người dậy lúc 3 giờ sáng chỉ khi thật sự cần. Với dịch vụ LLM, SLI có thể là tỉ lệ yêu cầu thành công, độ trễ p95, hoặc tỉ lệ đầu ra hợp lệ.

## Trực giác

SLO như hạn mức chi tiêu hằng tháng. Ngân sách lỗi là số tiền bạn được "tiêu" vào sự cố. Tiêu từ từ thì không sao; tiêu hết một nửa ngân sách trong một giờ là báo động đỏ. Cảnh báo theo **tốc độ tiêu** chứ không theo từng khoản chi nhỏ.

## Cơ chế chi tiết

- **SLI** (chỉ báo): đại lượng đo được, thường là tỉ lệ sự kiện tốt (`tốt / tổng`) như yêu cầu thành công hoặc nhanh hơn ngưỡng.
- **SLO**: mục tiêu cho SLI trong một cửa sổ (ví dụ 99,9% / 30 ngày).
- **Ngân sách lỗi** = `1 − SLO`. Với 99,9% / 30 ngày: 0,1% ≈ 43,2 phút ngừng hoạt động tương đương.
- **Burn rate** = `tỉ lệ lỗi hiện tại / ngân sách lỗi`. Bằng 1: hết ngân sách đúng cuối cửa sổ. Bằng 14,4 trong 1 giờ: tiêu `14,4 × 1h / 720h = 2%` ngân sách tháng.

**Cảnh báo đa cửa sổ, đa tốc độ đốt** (SRE Workbook):

| % ngân sách tiêu | Cửa sổ | Burn rate | Hành động |
| --- | --- | --- | --- |
| 2% | 1 giờ | 14,4 | Page |
| 5% | 6 giờ | 6 | Page |
| 10% | 3 ngày | 1 | Ticket |

Mỗi luật nên kèm một cửa sổ ngắn (khoảng 1/12 cửa sổ dài) để cảnh báo tự tắt khi sự cố đã hết. Ý tưởng: **page** khi tiêu nhanh (cần can thiệp ngay), **ticket** khi tiêu chậm nhưng bền (cần xử lý trong giờ làm việc).

**Chính sách ngân sách lỗi**: còn ngân sách thì tiếp tục ra tính năng; cạn thì ưu tiên độ ổn định. Đó là cách biến SLO thành quyết định, không chỉ biểu đồ.

```mermaid
flowchart TD
  M[SLI: tỉ lệ lỗi theo cửa sổ] --> B[Burn rate = lỗi / ngân sách]
  B --> R1{≥ 14,4 ở 1h\nvà 5 phút?}
  B --> R2{≥ 6 ở 6h\nvà 30 phút?}
  B --> R3{≥ 1 ở 3 ngày\nvà 6 giờ?}
  R1 -->|có| P1[PAGE]
  R2 -->|có| P2[PAGE]
  R3 -->|có| T[TICKET]
  P1 --> E[Chính sách:\nngân sách cạn => ưu tiên ổn định]
  P2 --> E
  T --> E
```

## Ví dụ chạy được

Thuần Python (CPU): tính ngân sách, tốc độ đốt và đánh giá các luật đa cửa sổ trên ba kịch bản. Dùng bảng 14,4 / 6 / 1 của SRE Workbook với cửa sổ ngắn tương ứng:

```python
SLO = 0.999
WINDOW_DAYS = 30
budget = 1 - SLO
print(
    f"SLO {SLO:.1%} trong {WINDOW_DAYS} ngày -> ngân sách lỗi {budget:.1%} = {budget * WINDOW_DAYS * 24 * 60:.1f} phút ngừng hoạt động"
)


def burn_rate(error_ratio):
    return error_ratio / budget


RULES = [
    (1, 5, 14.4, "PAGE"),
    (6, 30, 6.0, "PAGE"),
    (72, 360, 1.0, "TICKET"),
]  # (cửa sổ dài giờ, ngắn phút, burn rate, hành động)
for h, _, rate, action in RULES:
    print(
        f"burn rate {rate:>4} trong {h:>2}h tiêu {rate * h / (WINDOW_DAYS * 24):.1%} ngân sách -> {action}"
    )


def evaluate(err_long, err_short, rule):
    h, m, rate, action = rule
    return action if burn_rate(err_long) >= rate and burn_rate(err_short) >= rate else None


print("--- kịch bản")
cases = {
    "sự cố đang xảy ra (lỗi 2% cả 1h và 5ph)": (0.02, 0.02),
    "sự cố đã qua (1h còn cao, 5ph về 0.05%)": (0.02, 0.0005),
    "rò rỉ chậm (lỗi 0.15%)": (0.0015, 0.0015),
}
for name, (long_, short_) in cases.items():
    fired = [f"{r[3]}@{r[2]}x" for r in RULES if evaluate(long_, short_, r)]
    print(f"{name:<44} burn={burn_rate(long_):>5.1f}x  -> {fired or 'không cảnh báo'}")
```

Kết quả khi chạy (2026-12-01):

```
SLO 99.9% trong 30 ngày -> ngân sách lỗi 0.1% = 43.2 phút ngừng hoạt động
burn rate 14.4 trong  1h tiêu 2.0% ngân sách -> PAGE
burn rate  6.0 trong  6h tiêu 5.0% ngân sách -> PAGE
burn rate  1.0 trong 72h tiêu 10.0% ngân sách -> TICKET
--- kịch bản
sự cố đang xảy ra (lỗi 2% cả 1h và 5ph)      burn= 20.0x  -> ['PAGE@14.4x', 'PAGE@6.0x', 'TICKET@1.0x']
sự cố đã qua (1h còn cao, 5ph về 0.05%)      burn= 20.0x  -> không cảnh báo
rò rỉ chậm (lỗi 0.15%)                       burn=  1.5x  -> ['TICKET@1.0x']
```

Ba tình huống cho thấy: sự cố thật kích hoạt page; sự cố đã khắc phục **không** gây page nhờ cửa sổ ngắn; rò rỉ chậm chỉ tạo ticket. Con số lỗi tự đặt để minh họa; trong thực tế lấy từ chỉ số giám sát (bài Prometheus) và truy vấn cho từng cửa sổ.

## Trong production

- **Chọn SLI theo trải nghiệm người dùng** (yêu cầu thành công, độ trễ p95), không theo tài nguyên máy (CPU). Với LLM thêm: tỉ lệ đầu ra hợp lệ, thời gian tới token đầu.
- **Bắt đầu với SLO vừa phải** và hạ dần; SLO 99,99% đắt hơn nhiều bậc và đôi khi không cần.
- **Một nhóm SLO ít, rõ** cho mỗi dịch vụ; tránh hàng chục SLO không ai nhìn.
- **Ngân sách lỗi dùng cho quyết định**: đóng băng triển khai rủi ro khi cạn, như thỏa thuận với đội sản phẩm.
- **Cảnh báo phải hành động được**: mỗi page có runbook; page không cần hành động nên bỏ.
- **Kiểm thử cảnh báo** bằng sự cố giả (game day).

## Lỗi hay gặp

1. **Cảnh báo theo ngưỡng tức thời** ("lỗi > 1% trong 1 phút") gây nhiễu.
2. **SLO không gắn với người dùng** (CPU, bộ nhớ).
3. **Đặt SLO 100%**: không còn ngân sách để cải tiến.
4. **Không có chính sách khi ngân sách cạn**, nên SLO chỉ là biểu đồ.
5. **Quên cửa sổ ngắn**, page vẫn kêu sau khi sự cố đã hết.

## Câu hỏi phỏng vấn thường gặp

1. **SLI, SLO, SLA khác nhau thế nào?** Gợi ý: đo, mục tiêu, cam kết hợp đồng có hậu quả.
2. **Burn rate là gì, vì sao dùng cho cảnh báo?** Gợi ý: tốc độ tiêu ngân sách so với mức bền vững; cảnh báo theo mức độ nghiêm trọng và thời gian cạn.
3. **Ngân sách lỗi dùng để ra quyết định thế nào?** Gợi ý: còn thì ra tính năng, cạn thì ưu tiên ổn định; chính sách thỏa thuận trước.
