---
title: "Thiết kế bộ đánh giá và chống nhiễm benchmark"
track: evaluation-stats
order: 1
level: intermediate
prerequisites: []
est_minutes: 9
tags: [evaluation, benchmark, contamination, dataset, test-set]
sources:
  - title: "EleutherAI lm-evaluation-harness"
    url: "https://github.com/EleutherAI/lm-evaluation-harness"
    kind: official
    note: "Bộ khung chạy benchmark phổ biến; đọc cách họ định nghĩa task và prompt để thấy chi tiết ảnh hưởng điểm số."
  - title: "A Statistical Framework for Training Data Auditing of Large Language Models"
    url: "https://arxiv.org/abs/2611.26264"
    kind: paper
    published: 2026-11-19
    note: "Preprint mới, chưa bình duyệt. Theo abstract: khung thống kê cho việc xác định dữ liệu có nằm trong tập huấn luyện hay không, gồm cả phát hiện nhiễm benchmark."
  - title: "Benchmark Data Contamination of Large Language Models: A Survey"
    url: "https://arxiv.org/abs/2406.04244"
    kind: paper
    published: 2024-06-06
  - title: "Measuring Massive Multitask Language Understanding"
    url: "https://arxiv.org/abs/2009.03300"
    kind: paper
    published: 2020-09-07
quiz:
  - q: "Benchmark contamination (nhiễm benchmark) là gì?"
    options:
      - "Benchmark có nhiều nhãn sai"
      - "Mô hình vô tình đã thấy thông tin của bộ đánh giá trong dữ liệu huấn luyện, làm điểm số không phản ánh năng lực thật"
      - "Benchmark quá dễ"
      - "Benchmark chạy quá lâu"
    answer: 1
    explain: "Theo survey, đó là khi mô hình vô tình hấp thụ thông tin benchmark từ dữ liệu huấn luyện, dẫn tới kết quả đánh giá thiếu chính xác hoặc thiếu tin cậy."
  - q: "Bạn muốn chọn giữa hai mô hình cho sản phẩm của mình. Bộ đánh giá nào đáng tin nhất?"
    options:
      - "Điểm trung bình trên một benchmark công khai nổi tiếng"
      - "Một tập giữ riêng, lấy mẫu từ tác vụ thật của bạn, có nhãn đã rà soát, chia theo nhóm tình huống"
      - "Một vài câu hỏi bạn thấy hay"
      - "Số tham số của mô hình"
    answer: 1
    explain: "Benchmark công khai có thể nhiễm và không khớp tác vụ của bạn. Tập giữ riêng đại diện cho phân phối thật, có thể chia theo slice để thấy chỗ yếu, và chưa bị lộ."
  - q: "Cách phát hiện nhiễm nào là đơn giản nhất khi bạn có quyền truy cập dữ liệu huấn luyện?"
    options:
      - "Đo độ dài đầu ra"
      - "Tìm trùng lặp chuỗi (ví dụ n-gram dài) giữa tập test và dữ liệu huấn luyện"
      - "Hỏi mô hình có gian lận không"
      - "Tăng nhiệt độ lấy mẫu"
    answer: 1
    explain: "Khi có dữ liệu huấn luyện, kiểm tra trùng chuỗi dài là phép kiểm đơn giản và dễ giải thích. Khi không có (mô hình đóng), cần phép kiểm gián tiếp và thận trọng khi kết luận."
status: draft
last_verified: null
---

## Vì sao cần biết

Mọi quyết định "chọn mô hình/prompt nào" đều dựa trên một bộ đánh giá. Nếu bộ đó nhỏ, lệch phân phối, nhãn sai hay đã bị mô hình "học thuộc", con số bạn tin sẽ sai mà không có dấu hiệu nào báo. Thiết kế bộ đánh giá là kỹ năng nền tảng, đứng trước mọi kỹ thuật thống kê ở các bài sau.

## Trực giác

Bộ đánh giá là **đề thi**. Đề tốt: bao quát đúng thứ bạn cần giỏi, chấm công bằng, và học sinh chưa từng thấy đề. Nếu đề lọt ra ngoài (đã nằm trong sách ôn), điểm cao chỉ chứng tỏ trí nhớ. Với LLM, "sách ôn" là hàng nghìn tỉ token thu từ web, nơi benchmark công khai rất dễ nằm sẵn.

## Cơ chế chi tiết

**Thành phần của một bộ đánh giá**
- **Mẫu đại diện**: lấy từ tác vụ thật (log sản phẩm đã ẩn danh, ca khó được người dùng báo). Benchmark công khai như MMLU (57 tác vụ kiến thức) hữu ích để so sánh chung nhưng không thay thế tập của bạn.
- **Nhãn/tiêu chí chấm**: đáp án đúng rõ ràng, hoặc rubric kèm ví dụ. Nhãn nhập nhằng làm trần điểm thấp và nhiễu.
- **Slice**: gắn thẻ theo nhóm (ngôn ngữ, độ dài, loại câu hỏi, mức khó). Điểm trung bình che giấu nhóm yếu.
- **Kích thước**: đủ lớn để phân biệt hai mô hình (xem bài khoảng tin cậy). Thường cần hàng trăm mẫu mỗi slice quan tâm.
- **Tách tập**: dev (để chỉnh prompt), test giữ kín (chỉ chạy khi chốt). Chỉnh theo test là biến test thành dev.
- **Phiên bản hóa**: lưu cùng phiên bản prompt, tham số lấy mẫu, mã chấm.

**Nhiễm benchmark (BDC).** Theo survey: mô hình vô tình hấp thụ thông tin benchmark từ dữ liệu huấn luyện, làm đánh giá thiếu chính xác. Tín hiệu thường gặp: điểm cao bất thường trên benchmark cũ nhưng thấp trên biến thể mới; mô hình đọc thuộc lòng câu hỏi hoặc đáp án. Hướng giảm: dùng tập giữ riêng, làm mới liên tục, biến đổi mẫu (đổi tên, đổi số, diễn đạt lại), và kiểm tra trùng lặp chuỗi nếu có dữ liệu huấn luyện. Preprint trong Đọc thêm đưa ra khung thống kê cho việc phát hiện dữ liệu có nằm trong tập huấn luyện không.

```mermaid
flowchart LR
  L[Log sản phẩm\nđã ẩn danh] --> S[Lấy mẫu phân tầng]
  S --> R[Rà soát nhãn\n2 người, giải quyết bất đồng]
  R --> T[Gắn slice]
  T --> SP{Tách}
  SP --> DEV[Dev: chỉnh prompt]
  SP --> TEST[Test giữ kín:\nchạy khi chốt]
  TEST --> V[Phiên bản hóa\nprompt + tham số + mã chấm]
```

## Ví dụ chạy được

Kiểm tra trùng n-gram giữa tập test và một kho văn bản (thuần Python, CPU). Dùng n-gram theo từ, báo tỉ lệ câu test có ít nhất một n-gram chung:

```python
import re


def ngrams(text, n=8):
    words = re.findall(r"\w+", text.lower())
    return {" ".join(words[i : i + n]) for i in range(len(words) - n + 1)}


corpus = [
    "The quick brown fox jumps over the lazy dog near the river bank every single morning",
    "Photosynthesis converts light energy into chemical energy stored in glucose molecules",
]
test = [
    "the quick brown fox jumps over the lazy dog near the river",  # trích từ kho
    "Explain why the sky appears blue during the day and red at sunset",  # không có trong kho
]

seen = set().union(*(ngrams(doc) for doc in corpus))
for q in test:
    hit = bool(ngrams(q) & seen)
    print(f"{'NHIỄM ' if hit else 'sạch  '}| {q[:60]}")
print(f"tỉ lệ nhiễm: {sum(bool(ngrams(q) & seen) for q in test)}/{len(test)}")
```

Kết quả khi chạy (2026-12-01):

```
NHIỄM | the quick brown fox jumps over the lazy dog near the river
sạch  | Explain why the sky appears blue during the day and red at s
tỉ lệ nhiễm: 1/2
```

Đây là phép kiểm tối giản: khớp chuỗi bỏ sót trường hợp bị diễn đạt lại. Với kho thật cần cấu trúc dữ liệu phù hợp (băm, bộ lọc Bloom), nhưng nguyên lý giữ nguyên.

## Trong production

- **Bắt đầu nhỏ nhưng thật**: 100-300 mẫu từ log thật, nhãn rà soát, còn hơn 10.000 mẫu tổng hợp lệch miền.
- **Quy trình thêm ca lỗi**: mỗi lần sản phẩm hỏng, thêm ca đó vào bộ đánh giá (hồi quy).
- **Giữ test kín**: ghi log mỗi lần ai đó chạy; hạn chế số lần để khỏi "chỉnh theo test".
- **Mô hình đóng**: bạn không kiểm tra được dữ liệu huấn luyện, nên ưu tiên tập riêng chưa từng công bố và biến thể của benchmark.
- **Đồng bộ với CI**: chạy bộ đánh giá nhỏ trên mỗi thay đổi prompt/mô hình, bộ lớn theo lịch.

## Lỗi hay gặp

1. **Chỉnh prompt theo điểm test** rồi báo điểm test như hiệu năng thật.
2. **Một con số trung bình** thay vì kết quả theo slice.
3. **Nhãn do chính mô hình đang so sánh sinh ra** (thiên vị vòng tròn).
4. **Dùng benchmark công khai làm bằng chứng cho tác vụ khác miền** (ví dụ tiếng Việt, tài liệu nội bộ).
5. **Không ghi phiên bản prompt/tham số**, nên không tái lập được con số hôm qua.

## Câu hỏi phỏng vấn thường gặp

1. **Làm sao bạn xây bộ đánh giá cho một tính năng LLM mới?** Gợi ý: mẫu từ tác vụ thật, nhãn rà soát, slice, tách dev/test, phiên bản hóa, kích thước đủ phân biệt; thêm ca lỗi liên tục.
2. **[Benchmark contamination](/glossary/benchmark-contamination) là gì và phát hiện thế nào?** Gợi ý: mô hình đã thấy benchmark khi huấn luyện; kiểm tra trùng chuỗi, so điểm giữa bản gốc và bản biến đổi, dùng tập giữ riêng.
3. **Vì sao điểm trung bình có thể gây hiểu lầm?** Gợi ý: che giấu slice yếu, nhiễu do cỡ mẫu nhỏ, nhãn nhập nhằng.
