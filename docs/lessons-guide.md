# Hướng dẫn viết và review bài học

> Quy tắc được máy kiểm tra ở [`crawler/lessons.py`](../crawler/lessons.py) (`make lessons-lint`, chạy trong CI).
> Bài mẫu: [`lessons/inference-optimization/quantization-ptq-gptq-awq.md`](../lessons/inference-optimization/quantization-ptq-gptq-awq.md).

## Mục lục

1. [Nguyên tắc](#1-nguyên-tắc)
2. [Template](#2-template)
3. [Front-matter](#3-front-matter)
4. [Quy trình viết và review](#4-quy-trình-viết-và-review)
5. [Lịch học và ôn tập](#5-lịch-học-và-ôn-tập)
6. [Thuật ngữ (glossary)](#6-thuật-ngữ-glossary)
7. [Máy kiểm tra gì, người kiểm tra gì](#7-máy-kiểm-tra-gì-người-kiểm-tra-gì)

## 1. Nguyên tắc

- **Không bịa.** Mỗi khẳng định kỹ thuật phải truy được tới một nguồn trong `sources`. Không chắc thì viết "chưa rõ" hoặc bỏ.
- **Bỏ qua kiến thức quá cơ bản**, đi vào ứng dụng và bản chất. Mức `intermediate` hoặc `advanced`.
- **Đọc 8-12 phút trên điện thoại.** Đoạn ngắn, danh sách ngắn, code ngắn.
- **Chạy được trên máy 8 GB VRAM hoặc CPU.** Ví dụ code phải được chạy thật; dán kết quả thật và ghi ngày chạy.
- **Tiếng Việt**, giữ nguyên thuật ngữ và tiêu đề bài gốc bằng tiếng Anh.
- **Luôn bắt đầu ở `status: draft`.** Chỉ chủ dự án chuyển sang `reviewed`. Site hiện nhãn "Bản nháp" cho tới lúc đó.

## 2. Template

Thân bài có đúng 7 mục `##`, theo thứ tự (lint từ chối nếu sai):

| # | Mục | Nội dung |
| --- | --- | --- |
| 1 | Vì sao cần biết | Một đoạn, gắn với việc thật |
| 2 | Trực giác | Ví dụ đời thường, không công thức |
| 3 | Cơ chế chi tiết | Công thức, sơ đồ Mermaid nếu có luồng |
| 4 | Ví dụ chạy được | Code hoặc lệnh ngắn, kèm kết quả thật |
| 5 | Trong production | Cách dùng thật, đánh đổi, chi phí |
| 6 | Lỗi hay gặp | Lỗi thật, không phải lời khuyên chung chung |
| 7 | Câu hỏi phỏng vấn thường gặp | 2-3 câu, có gợi ý trả lời |
| 8 | Tài liệu tham khảo (trước đây "Đọc thêm") | **Site tự sinh từ `sources`**: tài liệu chính thức trước, rồi paper mới nhất trước |

Liên kết nội bộ viết dạng `/glossary/kv-cache` hoặc `/lesson/<track>/<slug>`; site tự thêm tiền tố `base`. Lint kiểm tra link tới thuật ngữ có tồn tại.

## 3. Front-matter

```yaml
---
title: "Tiêu đề"
track: inference-optimization   # phải khớp thư mục
order: 2                        # thứ tự trong track, không trùng
level: intermediate             # hoặc advanced
prerequisites: [inference-optimization/kv-cache-and-paged-attention]   # slug "<track>/<tên>"
est_minutes: 10                 # 5-15
tags: [quantization, inference] # dùng để liên kết với tin tức
sources:                        # BẮT BUỘC, tối thiểu 1 nguồn kind: official
  - {title: "...", url: "https://...", kind: official}
  - {title: "...", url: "https://arxiv.org/abs/...", kind: paper, published: 2026-11-29, note: "ghi chú ngắn"}
quiz:                           # đúng 3 câu, 3-5 đáp án, 1 đáp án đúng, có giải thích
  - q: "..."
    options: ["...", "...", "..."]
    answer: 1                   # chỉ số từ 0
    explain: "..."
status: draft                   # hoặc reviewed (khi đó phải có last_verified)
last_verified: null
---
```

- Paper phải có `published` và **xếp mới nhất trước**; lint từ chối nếu sai thứ tự. `published` phải đúng ngày v1 trên arXiv (công cụ `make verify-sources` đối chiếu).
- Preprint mới chưa bình duyệt: ghi vào `note` để người đọc biết.
- `note` còn dùng để nói vì sao nên đọc hoặc cảnh báo.

## 4. Quy trình viết và review

```mermaid
flowchart LR
  A[/add-lesson track chủ đề/] --> W[lesson-writer\nviết nháp, chạy code thật]
  W --> L[make lessons-lint\nmake verify-sources]
  L --> R[lesson-reviewer\nđối chiếu từng khẳng định]
  R --> D{Đạt?}
  D -- không --> F[Sửa] --> R
  D -- có --> M[Bạn duyệt]
  M --> P[status: reviewed\nlast_verified = hôm nay]
```

1. **Tìm paper**: `make papers Q="speculative decoding"` in paper mới nhất kèm abstract. Đọc abstract trước khi trích dẫn.
2. **Viết** theo template. Chạy ví dụ, dán kết quả thật.
3. **Kiểm tra máy**: `make lessons-lint` (cấu trúc), `make verify-sources` (link sống; mỗi paper arXiv: ID tồn tại, tiêu đề khớp, ngày khớp).
4. **Phản biện độc lập**: subagent `lesson-reviewer` (hoặc `/review-lessons`) đối chiếu từng khẳng định với nguồn và báo SAI/THIẾU/LỖI THỜI. Nó chỉ báo cáo.
5. **Duyệt**: bạn đọc, và nếu đạt thì đổi `status: reviewed`, đặt `last_verified` là ngày hôm nay.
6. **Giữ tươi**: chạy lại bước 3 và 4 định kỳ; nguồn đổi hoặc API đổi thì cập nhật `last_verified`.

## 5. Lịch học và ôn tập

- **Lịch**: mỗi ngày một bài, xoay vòng các track có bài (thứ tự cố định trong `TRACKS`); mỗi track đi lần lượt theo `order`. Thuật toán ở [`crawler/lessons.py::schedule`](../crawler/lessons.py) và bản TypeScript [`site/src/lib/schedule.ts`](../site/src/lib/schedule.ts); file [`tests/golden/schedule.json`](../tests/golden/schedule.json) khóa hai bên cho cùng kết quả.
- **Track ưu tiên** (trong Cài đặt) giới hạn lịch vào các track bạn chọn.
- **Quiz**: trả lời đủ 3 câu rồi kiểm tra; câu sai tạo thẻ ôn tập đến hạn hôm nay.
- **Ôn tập**: SM-2 đơn giản (xem [flows.md](flows.md) mục 4.4, [`site/src/lib/sm2.ts`](../site/src/lib/sm2.ts)). Bốn mức chấm: Quên (1), Khó (3), Tốt (4), Dễ (5).
- **Streak**: số ngày (giờ VN) liên tiếp đã hoàn thành quiz của một bài.
- Tiến độ lưu trong `localStorage`; Cài đặt có xuất/nhập JSON.

## 6. Thuật ngữ (glossary)

Mỗi thuật ngữ một file `glossary/<slug>.md`: `term`, `aliases`, `definition` (1-2 câu, ≤ 400 ký tự), `tags`, `sources` (≥ 1), `related_lessons`. Thân file là giải thích thêm (ngắn). Crawler dùng `term` và `aliases` để gắn "Học thêm" vào tin tức.

## 7. Máy kiểm tra gì, người kiểm tra gì

| Việc | Máy | Người/Reviewer |
| --- | --- | --- |
| Đủ 7 mục đúng thứ tự, front-matter hợp lệ, quiz đúng dạng | ✅ lint | |
| Có nguồn chính thức, paper xếp mới nhất trước, `published` | ✅ lint | |
| prerequisite tồn tại và không có vòng | ✅ lint | |
| Link sống, ID/tiêu đề/ngày paper arXiv khớp | ✅ `make verify-sources` | |
| Khẳng định kỹ thuật đúng so với nguồn | | ✅ `lesson-reviewer`, bạn |
| Số liệu trong ví dụ đúng với lần chạy | | ✅ chạy lại code |
| Bài có thực sự ở mức ứng dụng, không quá cơ bản | | ✅ bạn |
