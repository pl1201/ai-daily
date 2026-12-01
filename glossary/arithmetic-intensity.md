---
term: Arithmetic intensity (cường độ số học)
aliases: [roofline, cường độ số học]
definition: "Số phép tính dấu phẩy động trên mỗi byte dữ liệu di chuyển từ bộ nhớ; so với mức cân bằng của phần cứng để biết phép toán bị chặn bởi băng thông hay bởi tính toán."
tags: [gpu, performance, roofline]
sources:
  - title: "NVIDIA: GPU Performance Background User's Guide"
    url: "https://docs.nvidia.com/deeplearning/performance/dl-performance-gpu-background/index.html"
    kind: official
related_lessons: [ai-ml-foundations/transformer-compute-and-memory]
---

Decode LLM ở batch nhỏ có cường độ thấp nên bị chặn bởi băng thông bộ nhớ.
