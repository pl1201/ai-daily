---
term: Prometheus histogram
aliases: [histogram_quantile, histogram]
definition: "Loại chỉ số đếm quan sát theo các bucket cộng dồn cùng tổng và số lượng; phân vị tính bằng histogram_quantile là xấp xỉ có sai số tối đa bằng độ rộng bucket."
tags: [prometheus, monitoring]
sources:
  - title: "Prometheus: Histograms and summaries"
    url: "https://prometheus.io/docs/practices/histograms/"
    kind: official
related_lessons: [devops-sre/prometheus-grafana-monitoring]
---

Histogram cộng gộp được giữa các instance, còn phân vị của summary thì không.
