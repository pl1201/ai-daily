---
title: "Continuous batching và chunked prefill: cân bằng thông lượng và độ trễ"
track: inference-optimization
order: 4
level: advanced
prerequisites: [inference-optimization/kv-cache-and-paged-attention]
est_minutes: 9
tags: [continuous-batching, chunked-prefill, throughput, latency, serving, scheduling]
sources:
  - title: "vLLM documentation"
    url: "https://docs.vllm.ai/en/latest/"
    kind: official
    note: "Xem mục optimization và các tham số lập lịch (số chuỗi tối đa, số token mỗi bước, chunked prefill) của phiên bản bạn dùng."
  - title: "Quota-Based Aging for Prediction-Guided Scheduling in LLM Serving"
    url: "https://arxiv.org/abs/2610.17795"
    kind: paper
    published: 2026-10-13
    note: "Preprint mới, chưa bình duyệt. Theo abstract: ưu tiên yêu cầu ngắn giảm độ trễ trung bình nhưng làm trễ yêu cầu dài; đề xuất cơ chế hạn mức để tránh đói."
  - title: "Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve"
    url: "https://arxiv.org/abs/2403.02310"
    kind: paper
    published: 2024-03-04
  - title: "Efficient Memory Management for Large Language Model Serving with PagedAttention"
    url: "https://arxiv.org/abs/2309.06180"
    kind: paper
    published: 2023-09-12
  - title: "Orca: A Distributed Serving System for Transformer-Based Generative Models (OSDI '22)"
    url: "https://www.usenix.org/conference/osdi22/presentation/yu"
    kind: other
    note: "Bài gốc về lập lịch ở mức vòng lặp (iteration-level scheduling)."
quiz:
  - q: "Vì sao batching tĩnh (chờ cả mẻ xong mới nhận mẻ mới) kém hiệu quả với LLM?"
    options:
      - "Vì GPU không hỗ trợ batch"
      - "Vì các yêu cầu có số token sinh ra khác nhau; cả mẻ phải chờ yêu cầu dài nhất, các chỗ trống bị bỏ không"
      - "Vì batch tĩnh dùng nhiều KV cache hơn"
      - "Vì batch tĩnh bắt buộc dùng fp32"
    answer: 1
    explain: "Độ dài đầu ra không biết trước và chênh lệch lớn. Batching tĩnh giữ mẻ cho đến khi yêu cầu dài nhất kết thúc, trong khi các chỗ của yêu cầu đã xong bỏ trống. Continuous batching lấp chỗ trống ngay ở mỗi bước giải mã."
  - q: "Chunked prefill giải quyết vấn đề gì?"
    options:
      - "Prompt dài làm chậm cả các yêu cầu đang giải mã vì một bước prefill rất lớn chiếm GPU"
      - "Nén prompt xuống ít token hơn"
      - "Giảm kích thước trọng số"
      - "Làm KV cache nhỏ đi"
    answer: 0
    explain: "Prefill xử lý cả prompt nên bước dài và chiếm tính toán, làm các yêu cầu đang decode bị khựng (độ trễ giữa các token tăng vọt). Chia prefill thành các khối và trộn với decode cho lịch 'không khựng' (stall-free) như Sarathi-Serve."
  - q: "Theo định luật Little, nếu hệ thống đạt thông lượng 20 yêu cầu/giây và thời gian xử lý trung bình mỗi yêu cầu là 3 giây thì số yêu cầu đồng thời trung bình xấp xỉ bao nhiêu?"
    options:
      - "Khoảng 7"
      - "Khoảng 23"
      - "Khoảng 60"
      - "Khoảng 600"
    answer: 2
    explain: "L = λ · W = 20 × 3 = 60 yêu cầu đang trong hệ thống. Con số này quyết định cần bao nhiêu KV cache đồng thời."
status: draft
last_verified: null
---

## Vì sao cần biết

Cùng một GPU và cùng một mô hình, cách **lập lịch yêu cầu** có thể làm thông lượng chênh nhau gần gấp đôi, và cũng quyết định độ trễ đuôi (p99) người dùng cảm nhận. Nếu bạn tự vận hành dịch vụ LLM, hầu hết cờ tinh chỉnh quan trọng (số chuỗi đồng thời, số token mỗi bước, [chunked prefill](/glossary/chunked-prefill)) đều nằm ở đây.

## Trực giác

Xe buýt tĩnh: đợi đủ 8 khách, chạy hết tuyến, ai xuống sớm thì ghế trống tới cuối tuyến. Xe buýt liên tục: mỗi trạm ai xuống thì khách mới lên ngay, ghế không bỏ trống. Với LLM, "trạm" là mỗi bước sinh một token.

Điểm tinh tế thứ hai: có hai loại công việc khác bản chất. **Prefill** (đọc prompt) nặng tính toán và dài; **decode** (sinh từng token) nhẹ tính toán, bị chặn bởi băng thông bộ nhớ. Nhét một prefill lớn vào giữa các lượt decode làm mọi người đang chờ token kế tiếp bị khựng.

## Cơ chế chi tiết

**Continuous (iteration-level) batching.** Bộ lập lịch quyết định thành phần batch ở **mỗi bước giải mã**, không phải mỗi mẻ. Yêu cầu xong thì rời đi ngay, yêu cầu mới vào ngay nếu còn chỗ và còn [KV cache](/glossary/kv-cache). Bài Orca đề xuất lập lịch ở mức vòng lặp; vLLM kết hợp với [PagedAttention](/glossary/paged-attention) để chỗ trống về KV cũng được lấp.

**Các số đo.** TTFT (thời gian tới token đầu) chịu ảnh hưởng của hàng đợi và prefill; TPOT/ITL (thời gian giữa các token) chịu ảnh hưởng của kích thước batch decode và việc prefill xen vào; thông lượng (token/giây) tăng theo batch nhưng độ trễ mỗi token cũng tăng.

**Chunked prefill.** Theo abstract của Sarathi-Serve: prefill có độ trễ cao và làm đầy tính toán GPU, decode độ trễ thấp nhưng tận dụng tính toán kém; ghép chúng gây đánh đổi thông lượng-độ trễ. Sarathi-Serve chia prefill thành các khối gần bằng nhau và tạo lịch "stall-free" thêm yêu cầu mới vào batch mà không dừng các lượt decode đang chạy, đồng thời làm batch đồng đều hơn để bớt "bong bóng" ở pipeline.

**Định luật Little.** Số yêu cầu đồng thời trung bình `L = λ · W` (thông lượng nhân thời gian ở lại hệ thống). Dùng nó để suy ra KV cache cần có.

```mermaid
flowchart TD
  Q[Hàng đợi yêu cầu] --> S{Mỗi bước: còn chỗ?\ncòn KV cache?}
  S -->|có| P[Nhận yêu cầu mới:\ntính prefill theo khối]
  S -->|không| D[Chỉ chạy decode]
  P --> B[Batch bước này =\ndecode đang chạy + một khối prefill]
  D --> B
  B --> G[Chạy một bước trên GPU]
  G --> F{Có yêu cầu xong?}
  F -->|có| R[Trả kết quả,\nthu hồi KV] --> S
  F -->|không| S
```

**Lập lịch theo độ dài dự đoán.** Ưu tiên yêu cầu ngắn giảm độ trễ trung bình nhưng có nguy cơ làm đói yêu cầu dài. Preprint trong mục Đọc thêm xử lý bằng hạn mức khi "lão hóa" yêu cầu.

## Ví dụ chạy được

Mô phỏng thuần Python so batching tĩnh với liên tục: 2.000 yêu cầu có số token cần sinh ngẫu nhiên 10-500, 8 chỗ, mỗi bước giải mã tốn như nhau bất kể thành phần:

```python
import random

random.seed(0)
SLOTS, N = 8, 2000
out_len = [random.randint(10, 500) for _ in range(N)]


def static_batching(lengths, slots):
    return sum(max(lengths[i : i + slots]) for i in range(0, len(lengths), slots))


def continuous_batching(lengths, slots):
    queue, running, steps = list(lengths), [], 0
    while queue or running:
        while queue and len(running) < slots:
            running.append(queue.pop())
        steps += 1
        running = [r - 1 for r in running if r - 1 > 0]
    return steps


total = sum(out_len)
for name, fn in (("tĩnh", static_batching), ("liên tục", continuous_batching)):
    s = fn(out_len, SLOTS)
    print(
        f"{name:<9} {s:>7} bước | {total / s:5.2f} token/bước | lấp đầy {total / (s * SLOTS):5.1%}"
    )
```

Kết quả khi chạy (2026-12-01):

```
tĩnh       112086 bước |  4.52 token/bước | lấp đầy 56.6%
liên tục    63628 bước |  7.97 token/bước | lấp đầy 99.6%
```

Cùng khối lượng công việc, liên tục dùng ít hơn khoảng 1,76 lần số bước. Đây là mô hình đơn giản (mọi bước tốn như nhau, bỏ qua prefill và KV) nên chỉ minh họa nguyên lý; mức cải thiện thật phụ thuộc phân phối độ dài và phần cứng.

## Trong production

- **Đặt giới hạn có chủ đích**: số chuỗi đồng thời tối đa và số token tối đa mỗi bước. Quá thấp thì bỏ phí GPU; quá cao thì độ trễ mỗi token tăng và KV cache cạn.
- **Chunked prefill** thường đáng bật khi có prompt dài trộn với yêu cầu ngắn; đo p99 của ITL trước và sau.
- **Đo theo [SLO](/glossary/slo)** (ví dụ TTFT p95 dưới X giây, ITL p95 dưới Y ms) rồi tìm thông lượng lớn nhất thỏa SLO, thay vì tối đa thông lượng một mình.
- **Tách prefill và decode** ra các nhóm máy riêng là hướng khác khi quy mô lớn; chỉ cân nhắc khi đã đo được vấn đề.
- **Giữ headroom**: tải biến động; dùng Little để tính số chuỗi đồng thời lúc đỉnh.

## Lỗi hay gặp

1. **Tối ưu thông lượng bằng benchmark trên prompt đều nhau**, trong khi tải thật có phân phối độ dài đuôi dài.
2. **Chỉ nhìn trung bình**, bỏ qua p95/p99 của TTFT và ITL.
3. **Tăng batch tối đa vô hạn** làm KV cache cạn và gây preemption (bị đẩy ra và tính lại) khiến độ trễ vọt.
4. **Bật spec decoding và batch lớn cùng lúc mà không đo**: hai kỹ thuật cạnh tranh về tính toán.
5. **Không giới hạn độ dài đầu ra**: một yêu cầu vô tận giữ chỗ lâu.

## Câu hỏi phỏng vấn thường gặp

1. **[Continuous batching](/glossary/continuous-batching) khác static batching thế nào và vì sao tốt hơn?** Gợi ý: lập lịch ở mỗi bước, lấp chỗ trống ngay, không chờ yêu cầu dài nhất; lấp đầy GPU hơn.
2. **Prefill và decode khác nhau ra sao, vì sao ghép chúng khó?** Gợi ý: prefill chặn bởi tính toán, decode chặn bởi băng thông; prefill lớn làm decode khựng; chunked prefill giải quyết.
3. **Làm sao chọn kích thước batch/số chuỗi đồng thời?** Gợi ý: bắt đầu từ SLO độ trễ, dùng Little để tính đồng thời, đối chiếu giới hạn KV cache, đo p95/p99.
