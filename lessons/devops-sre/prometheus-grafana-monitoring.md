---
title: "Prometheus: loại chỉ số, histogram và sai số của phân vị"
track: devops-sre
order: 5
level: intermediate
prerequisites: [devops-sre/slo-sli-error-budgets]
est_minutes: 9
tags: [prometheus, grafana, metrics, histogram, monitoring, promql]
sources:
  - title: "Prometheus: Histograms and summaries"
    url: "https://prometheus.io/docs/practices/histograms/"
    kind: official
    note: "Nguồn của khẳng định sai số phân vị bị giới hạn bởi độ rộng bucket."
  - title: "Prometheus: Query functions (histogram_quantile)"
    url: "https://prometheus.io/docs/prometheus/latest/querying/functions/"
    kind: official
  - title: "Prometheus: Overview"
    url: "https://prometheus.io/docs/introduction/overview/"
    kind: official
quiz:
  - q: "Vì sao dùng `histogram_quantile` trên histogram cho phân vị chỉ là xấp xỉ?"
    options:
      - "Vì Prometheus lấy mẫu ngẫu nhiên"
      - "Vì dữ liệu chỉ lưu số đếm theo từng bucket nên phân vị được nội suy tuyến tính trong bucket, giả định phân bố đều; sai số tối đa bằng độ rộng bucket chứa phân vị"
      - "Vì histogram bị mất dữ liệu"
      - "Vì Grafana làm tròn"
    answer: 1
    explain: "Tài liệu Prometheus: sai số của histogram bị giới hạn bởi độ rộng bucket mà phân vị rơi vào; hàm histogram_quantile giả định phân bố đều trong bucket (nội suy tuyến tính)."
  - q: "Loại chỉ số nào phù hợp cho 'tổng số yêu cầu đã phục vụ' và cách dùng đúng?"
    options:
      - "Gauge, đọc trực tiếp"
      - "Counter (chỉ tăng); dùng `rate()`/`increase()` để biết tốc độ trong một khoảng"
      - "Histogram, đọc giá trị lớn nhất"
      - "Summary"
    answer: 1
    explain: "Counter chỉ tăng (và về 0 khi tiến trình khởi động lại); giá trị tuyệt đối ít hữu ích, nên dùng rate/increase theo cửa sổ."
  - q: "Nhãn (label) có bao nhiêu giá trị khác nhau ảnh hưởng thế nào đến Prometheus?"
    options:
      - "Không ảnh hưởng"
      - "Mỗi tổ hợp giá trị nhãn là một chuỗi thời gian; nhãn có tập giá trị không giới hạn (user id, URL đầy đủ) làm số chuỗi bùng nổ và hệ thống chậm/hết bộ nhớ"
      - "Làm chỉ số chính xác hơn"
      - "Chỉ ảnh hưởng Grafana"
    answer: 1
    explain: "Thiết kế nhãn là chuyện kiểm soát cardinality: dùng nhãn có tập giá trị nhỏ, hữu hạn (mã trạng thái, tên endpoint đã chuẩn hóa), tránh định danh duy nhất."
status: draft
last_verified: null
---

## Vì sao cần biết

Prometheus là hệ thống chỉ số mặc định trong thế giới Kubernetes, và Grafana là lớp hiển thị phổ biến. Với dịch vụ ML bạn cần trả lời nhanh: yêu cầu/giây là bao nhiêu, độ trễ p95 là bao nhiêu, GPU còn dư không, tỉ lệ lỗi có đang đốt ngân sách [SLO](/glossary/slo) không. Các câu trả lời này nằm ở cách bạn đo (loại chỉ số, bucket) và cách bạn hỏi (PromQL). Sai ở bước đo thì mọi biểu đồ phía sau đều sai.

## Trực giác

Prometheus giống người đi ghi đồng hồ điện: cứ vài chục giây ghé từng nhà (đích scrape) đọc số trên đồng hồ (endpoint `/metrics`) và ghi vào sổ có đánh dấu thời gian. Đồng hồ chỉ cho **số tích lũy** hoặc **số hiện tại**; muốn biết "bao nhiêu mỗi giây" bạn phải lấy hiệu giữa hai lần đọc.

## Cơ chế chi tiết

**Mô hình**: Prometheus *kéo* (scrape) chỉ số từ các endpoint theo chu kỳ, lưu thành chuỗi thời gian định danh bằng tên chỉ số và tập nhãn.

**Bốn loại chỉ số**
- **Counter**: chỉ tăng (reset khi tiến trình khởi động lại): số yêu cầu, số lỗi, số token. Luôn dùng `rate()` hoặc `increase()`.
- **Gauge**: lên xuống: bộ nhớ đang dùng, độ dài hàng đợi, số yêu cầu đang xử lý.
- **Histogram**: đếm số quan sát theo bucket cộng dồn (`le`), cộng `_sum` và `_count`: độ trễ, kích thước.
- **Summary**: tính phân vị phía client (không cộng gộp được giữa các instance).

**Histogram và phân vị.** Bạn chọn ranh giới bucket trước. `histogram_quantile(0.95, ...)` tìm bucket chứa phân vị rồi **nội suy tuyến tính** trong bucket, tức là giả định phân bố đều trong bucket; theo tài liệu, sai số bị giới hạn bởi độ rộng bucket. Hệ quả: bucket phải dày ở quanh ngưỡng SLO của bạn (ví dụ quanh 0,5 giây nếu SLO nói p95 < 0,5 giây). Ưu điểm lớn: [histogram](/glossary/prometheus-histogram) **cộng gộp được** giữa nhiều instance, summary thì không.

**Cardinality.** Mỗi tổ hợp nhãn là một chuỗi thời gian. Nhãn có giá trị vô hạn (id người dùng, URL kèm tham số) làm số chuỗi bùng nổ. Giữ nhãn ở tập hữu hạn nhỏ (endpoint chuẩn hóa, mã trạng thái, tên mô hình).

**Với LLM.** Chỉ số hữu ích: counter token vào/ra theo mô hình, histogram thời gian tới token đầu và thời gian giữa các token, gauge độ dài hàng đợi và số yêu cầu đang chạy, tỉ lệ sử dụng GPU/bộ nhớ (qua exporter của hãng GPU).

```mermaid
flowchart LR
  A[Ứng dụng\n/metrics] -->|scrape mỗi 15-30s| P[(Prometheus\nTSDB)]
  N[Exporter GPU/node] -->|scrape| P
  P --> Q[PromQL:\nrate, histogram_quantile]
  Q --> G[Grafana\nbảng điều khiển]
  P --> AM[Alertmanager\ncảnh báo theo SLO]
```

## Ví dụ chạy được

Thuần Python (CPU): tự cài cách Prometheus xây histogram (bucket tích lũy) và `histogram_quantile` (nội suy tuyến tính), rồi so với phân vị chính xác trên 20.000 độ trễ tổng hợp kiểu log-normal:

```python
import bisect, random

random.seed(0)
BUCKETS = [0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10]  # ranh giới bucket (giây)


def observe(values):
    counts = [0] * (len(BUCKETS) + 1)  # +1 cho bucket +Inf
    for v in values:
        counts[bisect.bisect_left(BUCKETS, v)] += 1
    cumulative, run = [], 0
    for c in counts:
        run += c
        cumulative.append(run)  # histogram lưu số đếm tích lũy (le)
    return cumulative


def histogram_quantile(q, cumulative):
    total = cumulative[-1]
    rank = q * total
    for i, c in enumerate(cumulative):
        if c >= rank:
            if i == len(BUCKETS):  # rơi vào +Inf: trả về cận trên cuối cùng
                return BUCKETS[-1]
            lower = BUCKETS[i - 1] if i else 0.0
            prev = cumulative[i - 1] if i else 0
            return lower + (BUCKETS[i] - lower) * (rank - prev) / (c - prev)


lat = [random.lognormvariate(-1.2, 0.9) for _ in range(20000)]
exact = lambda q: sorted(lat)[int(q * len(lat))]
cum = observe(lat)
print(f"{'phân vị':<8}{'chính xác':>11}{'xấp xỉ bucket':>15}{'sai số':>9}")
for q in (0.5, 0.9, 0.99):
    e, a = exact(q), histogram_quantile(q, cum)
    print(f"p{int(q * 100):<7}{e:>10.3f}s{a:>14.3f}s{(a - e) / e:>9.1%}")
```

Kết quả khi chạy (2026-12-01):

```
phân vị   chính xác  xấp xỉ bucket   sai số
p50          0.302s         0.319s     5.7%
p90          0.955s         0.978s     2.5%
p99          2.426s         2.484s     2.4%
```

Sai số lớn nhất ở p50 vì phân vị rơi vào bucket 0,25-0,5 rộng và phân bố không đều trong bucket, đúng như tài liệu nói. Với bộ bucket này, p50 sai 5,7% còn p90/p99 sai khoảng 2,5%: nếu SLO của bạn nằm quanh 0,3 giây, hãy thêm bucket (0,3; 0,35...) quanh đó. Đây là mô phỏng với phân phối tự đặt, không phải đo dịch vụ thật.

**Một vài truy vấn PromQL tiêu biểu** (tên chỉ số là ví dụ, không phải chỉ số có sẵn):

```
# yêu cầu/giây trong 5 phút, theo mã trạng thái
sum by (status) (rate(http_requests_total[5m]))

# tỉ lệ lỗi 5xx
sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m]))

# độ trễ p95 cộng gộp mọi instance
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))
```

## Trong production

- **Chọn bucket theo SLO** của bạn; kiểm tra sai số ở phân vị quan tâm.
- **Kiểm soát cardinality** ngay từ lúc thiết kế nhãn; theo dõi số chuỗi hoạt động.
- **Dùng recording rules** cho các truy vấn nặng/hay dùng (ví dụ tỉ lệ lỗi theo cửa sổ) để cảnh báo SLO nhanh và rẻ.
- **Cảnh báo bằng Alertmanager** theo [burn rate](/glossary/error-budget) (bài SLO), không theo từng đợt tăng nhất thời.
- **Grafana**: bảng điều khiển theo câu hỏi (RED: rate, errors, duration) cho dịch vụ; thêm dòng ngưỡng SLO.
- **Lưu giữ dài hạn** cần lưu trữ ngoài (Prometheus mặc định lưu ngắn hạn cục bộ).

## Lỗi hay gặp

1. **Vẽ counter thô** thay vì `rate()`.
2. **Tính trung bình của các phân vị** giữa instance (sai); cộng gộp bucket rồi mới tính phân vị.
3. **Bucket mặc định** không khớp thang độ trễ của LLM (giây đến chục giây), nên phân vị kém chính xác.
4. **Nhãn chứa id duy nhất**, làm nổ cardinality.
5. **`rate()` trên khoảng quá ngắn** (ít hơn vài lần scrape) cho kết quả nhiễu hoặc trống.

## Câu hỏi phỏng vấn thường gặp

1. **Bốn loại chỉ số của Prometheus và khi nào dùng?** Gợi ý: counter + rate, gauge, histogram (cộng gộp được), summary (không cộng gộp).
2. **`histogram_quantile` tính thế nào và sai số ở đâu?** Gợi ý: nội suy tuyến tính trong bucket, sai số tối đa bằng độ rộng bucket; chọn bucket quanh SLO.
3. **Cardinality là gì và vì sao quan trọng?** Gợi ý: số chuỗi thời gian = số tổ hợp nhãn; nhãn không giới hạn làm nổ bộ nhớ.
