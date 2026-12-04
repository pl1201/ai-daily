# Đề xuất thiết kế: mục "Đào sâu" (học AI bằng AI)

> **Trạng thái: đã hiện thực 2026-12-04** (ADR-0009): cả AI/ML lẫn Quant, gia sư là prompt sao chép, một gói mỗi 2-3 tuần.
> Đã có: trang `/dao-sau`, trang gói 5 chặng, prompt sao chép theo 5 bậc, nhật ký (có mục "gia sư AI sai ở đâu"), bài phân tích + rubric + xuất .md, nút "Đào sâu" trên mọi thẻ paper, bước tùy chọn trong buổi học tối, đồng bộ Gist, `make deepdive-lint` trong CI. Hai gói: **Linear attention và delta rule** (AI/ML, 3 tuần) và **IR sau chi phí giao dịch** (Quant, 2 tuần).
> **Để sau:** biến câu tự giải thích được thành thẻ SM-2; thêm gói (dùng `deepdive-lint` để kiểm).
> Cảm hứng: câu chuyện một học sinh tự học Machine Learning bằng cách dùng chatbot làm gia sư 1-1, đọc paper, đào mã nguồn, viết bài phân tích kỹ thuật, rồi được giới nghiên cứu chú ý. Các chi tiết của câu chuyện (tên, ngày, công trình, lời khen) **chưa được kiểm chứng** nên **không** đưa vào site; chỉ dùng **phương pháp**.

## 1. Ý tưởng cốt lõi

Câu chuyện có một vòng lặp lặp lại được, không cần thiên tài:

> **Chọn một chủ đề hẹp → đọc paper → hỏi gia sư AI tới khi tự giải thích được → đọc mã nguồn thật → tự cài lại bản nhỏ → viết bài phân tích công khai → nhận phản hồi → chủ đề kế tiếp sâu hơn.**

Site hiện dạy **rộng** (một bài mỗi ngày, quiz, ôn tập). Mục mới dạy **sâu**: mỗi lần 2-3 tuần cho một chủ đề, kết thúc bằng một sản phẩm thật (bài phân tích + mã chạy được) mà người khác đọc được. Đó là thứ biến việc học thành "bằng chứng năng lực".

## 2. Nguyên tắc (giữ nguyên quy tắc dự án)

| Nguyên tắc | Hệ quả thiết kế |
| --- | --- |
| Không backend, không dịch vụ trả phí (ADR-0001), không GitHub Models (ADR-0002) | **Không gọi API AI từ site.** "Gia sư" là chatbot bạn đang dùng (Gemini, Claude, ChatGPT...) qua **prompt soạn sẵn để sao chép**; tùy chọn Ollama chạy trên máy (đã có provider) |
| Không bịa, mọi khẳng định có nguồn | Mỗi gói đào sâu có paper arXiv **đã kiểm chứng** (`make verify-sources`) và đường dẫn tới đúng file mã nguồn. Prompt bắt gia sư AI **chỉ ra đoạn nào trong paper** cho mỗi câu trả lời |
| AI có thể sai | Nhật ký có mục **"Gia sư AI sai ở đâu"**: phát hiện AI sai là một kỹ năng được ghi nhận, không phải chuyện xấu |
| Ví dụ chạy trên CPU hoặc GPU ≤ 8 GB | Bài tập cài lại luôn ở quy mô nhỏ (vài nghìn tham số, dữ liệu giả), có kết quả kiểm bằng test |
| Dữ liệu cá nhân chỉ ở localStorage, repo public | Nhật ký đào sâu và bản nháp bài viết nằm trong trình duyệt (đồng bộ được qua Gist mã hóa đã có) |
| Nội dung mới luôn `draft` | Gói đào sâu do dự án soạn cũng là bản nháp cho tới khi bạn duyệt ở `/duyet` |

## 3. Trải nghiệm người dùng

### 3.1 Trang `/dao-sau`: danh sách gói

```
┌──────────────────────────────────────────────┐
│ Đào sâu                                      │
│ Học một chủ đề tới mức tự giải thích và tự   │
│ cài lại được. Mỗi gói 2-3 tuần.              │
├──────────────────────────────────────────────┤
│ ĐANG LÀM                                     │
│ Linear attention và delta rule      ▓▓▓░░ 3/5│
│ Chặng 3: đọc mã nguồn · còn 9 ngày           │
├──────────────────────────────────────────────┤
│ GỢI Ý TIẾP THEO                              │
│ ▸ KV cache và PagedAttention        (cơ bản) │
│ ▸ Lượng tử hóa GPTQ                 (vừa)    │
│ ▸ Speculative decoding              (vừa)    │
│                                              │
│ Từ paper hôm nay:                            │
│ ▸ "..." (arXiv, 03/12)  [Đào sâu paper này]  │
└──────────────────────────────────────────────┘
```

### 3.2 Một gói đào sâu: 5 chặng

```
 1 Bản đồ        2 Hỏi gia sư      3 Đọc mã        4 Tự cài lại     5 Viết & chia sẻ
 (1-2 ngày)      (3-4 ngày)        (2-3 ngày)      (3-4 ngày)       (2-3 ngày)
 ─────────────────────────────────────────────────────────────────────────────►
 paper, kiến      thang câu hỏi     file + dòng      script nhỏ,      bài phân tích
 thức cần trước   5 bậc, prompt     then chốt,       test tự kiểm     theo khung, tự
 (link bài học    sao chép,         câu hỏi khi      kết quả          chấm rubric,
 sẵn có)          nhật ký           đọc mã                            xuất .md
```

**Chặng 1, Bản đồ.** Paper chính (đã kiểm chứng), 2-3 paper liên quan mới nhất trước, các bài học sẵn có cần đọc trước (liên kết tới `/lesson/...`), và một câu "sau gói này bạn sẽ tự làm được gì".

**Chặng 2, Hỏi gia sư.** Thang câu hỏi 5 bậc, mỗi bậc có prompt sao chép một chạm:

| Bậc | Câu hỏi mẫu | Bạn đạt khi |
| --- | --- | --- |
| 1. Là gì | "Vấn đề mà paper giải quyết là gì, bằng một đoạn?" | nói lại không cần nhìn |
| 2. Vì sao | "Cách cũ hỏng ở đâu, bằng số liệu trong paper?" | chỉ ra được bảng/hình |
| 3. Thế nào | "Dẫn từng bước công thức chính" | tự viết lại công thức |
| 4. Đánh đổi | "Khi nào cách này tệ hơn cách cũ?" | nêu 2 giới hạn |
| 5. Mở rộng | "Nếu thay X bằng Y thì sao?" | có một câu hỏi của riêng bạn |

Prompt mẫu (gia sư kiểu Socrates, chống bịa):

```
Bạn là gia sư 1-1 cho tôi về paper "<tiêu đề>" (<link arXiv>).
Quy tắc: (1) Đừng đưa đáp án ngay; hỏi ngược tôi một câu để tôi tự nghĩ trước.
(2) Mỗi khẳng định phải chỉ ra mục/công thức/bảng trong paper; không chắc thì nói "không chắc".
(3) Khi tôi trả lời, chỉ ra chỗ sai cụ thể. (4) Dùng tiếng Việt, giữ thuật ngữ tiếng Anh.
Câu hỏi bậc <n>: <câu hỏi>
```

**Chặng 3, Đọc mã.** Link tới đúng file và khoảng dòng trong repo chính thức, kèm câu hỏi khi đọc ("tensor này có kích thước gì?", "vì sao chia làm chunk?").

**Chặng 4, Tự cài lại.** Một script nhỏ chạy CPU với test tự kiểm (ví dụ: so bản cài đặt song song với bản tuần tự, sai số < 1e-5). Dự án chạy sẵn lời giải mẫu trong CI như `make lessons-run`.

**Chặng 5, Viết và chia sẻ.** Khung bài phân tích (bối cảnh, trực giác, công thức tự dẫn, mã, thí nghiệm nhỏ, giới hạn, tài liệu), rubric tự chấm, nút **Xuất .md** để đăng lên blog/dev.to/GitHub. Đăng ở đâu là việc của bạn; site không đăng thay.

### 3.3 Nhật ký đào sâu (riêng tư)

```
┌ Nhật ký · Linear attention ─────────────────┐
│ Hôm nay hiểu được: ...                       │
│ Còn vướng: ...                               │
│ Gia sư AI sai ở đâu: nói delta rule là ...,  │
│   paper mục 3.2 nói ngược lại       [+1 bắt] │
│ Thời gian: 75 phút      Chặng: 2 · bậc 3/5   │
└──────────────────────────────────────────────┘
```

Thống kê hiện trên trang: số gói xong, số bài phân tích đã viết, số lần bắt được AI sai, chuỗi ngày đào sâu.

### 3.4 Gắn với phần đã có

- **Tin paper hằng ngày:** mỗi paper có nút "Đào sâu paper này" tạo gói nháp tự động từ metadata (tiêu đề, abstract, link), với thang câu hỏi chung. Không dùng AI để sinh nội dung.
- **Buổi học tối:** ngày không học Quant có bước "Đào sâu 45 phút" nếu đang có gói dở.
- **Ôn tập SM-2:** câu tự giải thích được ở bậc 3-4 thành thẻ ôn.
- **Duyệt nội dung, đồng bộ Gist, Telegram tối:** dùng lại nguyên cơ chế đã có.

## 4. Dữ liệu

| Thứ | Ở đâu | Công khai? |
| --- | --- | --- |
| Gói đào sâu do dự án soạn | `deepdives/<slug>.md` (front-matter: paper, mã nguồn, câu hỏi theo bậc, bài tập) + `deepdives/<slug>_solution.py` | Có, `draft` tới khi duyệt |
| Gói tự tạo từ paper hằng ngày | localStorage | Không |
| Nhật ký, bản nháp bài viết, tiến độ | localStorage `ai-daily:deep:v1` (hoặc gộp vào khóa Quant để dùng chung đồng bộ) | Không |

## 5. Gói thử nghiệm đầu tiên (đề xuất)

| Gói | Vì sao | Cần kiểm chứng trước khi viết |
| --- | --- | --- |
| Linear attention và delta rule | đúng loại chủ đề trong câu chuyện; nối tiếp bài KV cache đã có | paper và repo chính thức qua `make verify-sources` |
| KV cache và PagedAttention | đã có bài học nền, dễ cài lại bản nhỏ | như trên |
| Lượng tử hóa kiểu GPTQ | đã có bài học, thí nghiệm nhỏ chạy CPU | như trên |

## 6. Các bước nếu được duyệt

1. **Tài liệu:** ADR-0009, luồng 4.14 trong `docs/flows.md`.
2. **Khung:** định dạng gói + lint (`make deepdive-lint`), lời giải mẫu chạy trong CI.
3. **Trang:** `/dao-sau`, trang gói 5 chặng, prompt sao chép, nhật ký, xuất .md, nút "Đào sâu paper này".
4. **Gói đầu tiên:** "Linear attention và delta rule", có nguồn đã kiểm chứng và script cài lại chạy CPU.
5. **Gắn kết:** bước trong buổi học tối, thẻ SM-2, test Playwright.

## 7. Câu hỏi cần bạn chốt

1. Mục này dành cho AI/ML nói chung, hay ưu tiên chủ đề phục vụ ôn thi Quant?
2. Gia sư: chỉ prompt sao chép (đơn giản, dùng chatbot bạn quen), hay thêm tùy chọn hỏi thẳng Ollama trên máy bạn?
3. Nhịp: 1 gói mỗi 2-3 tuần có hợp với lịch học tối của bạn không?
