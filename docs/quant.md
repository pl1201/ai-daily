# Mục Quant: ôn thi WorldQuant

> Đặc tả gốc: [`QUANT.md`](../QUANT.md). Quyết định thiết kế: [ADR-0006](decisions/ADR-0006-quant-section.md). Luồng: [flows.md](flows.md) mục 4.7 và 4.8.
> **Trạng thái:** đang xây theo các bước Q0-Q8 (bảng ở mục 9). Tài liệu này mô tả thiết kế và được cập nhật khi từng bước xong; phần chưa làm ghi rõ "chưa có".

## Mục lục

1. [Mục Quant làm gì](#1-mục-quant-làm-gì)
2. [Quy tắc bất di bất dịch](#2-quy-tắc-bất-di-bất-dịch)
3. [Bám lộ trình: `plan.yaml`](#3-bám-lộ-trình-planyaml)
4. [Bài xác suất](#4-bài-xác-suất)
5. [Viết script mô phỏng](#5-viết-script-mô-phỏng)
6. [Thi thử](#6-thi-thử)
7. [Nhật ký alpha](#7-nhật-ký-alpha)
8. [Bài học quant, tin quant, thông báo](#8-bài-học-quant-tin-quant-thông-báo)
9. [Trạng thái các bước](#9-trạng-thái-các-bước)
10. [Bản quyền](#10-bản-quyền)
11. [Để sau và giới hạn](#11-để-sau-và-giới-hạn)

## 1. Mục Quant làm gì

Một khu riêng ở `/quant` cho lộ trình 6 tháng (23/11/2026 - 23/5/2027), học buổi tối 1-2 giờ trên máy tính, mục tiêu: qua bài test toán và xác suất có giờ, qua phỏng vấn về chính các alpha của bạn, thi IQC 2027.

| Trang | Việc |
| --- | --- |
| `/quant` | việc tối nay theo tuần mẫu, giai đoạn hiện tại, đếm ngược tới mốc gần nhất, tiến độ so với mốc, checklist tháng |
| `/quant/problem` và `/quant/problem/<slug>` | bài xác suất của ngày và kho bài: đề, đồng hồ, gợi ý, lời giải, mô phỏng, tự chấm |
| `/quant/mock` | thi thử 45 phút, 10 câu, lịch sử và biểu đồ điểm theo tuần |
| `/quant/journal` | nhật ký alpha, thống kê, luyện trình bày 2 phút, export JSON/CSV |
| `/tracks`, `/lesson/...` | 5 track bài học quant (không vào bài học AI/Ops hằng ngày) |

## 2. Quy tắc bất di bất dịch

1. **Dữ liệu cá nhân không vào repo.** Repo là public. Tiến độ, thẻ ôn tập, điểm thi thử, checklist đã tick và **nhật ký alpha** chỉ nằm trong localStorage khóa `ai-daily:quant:v1` (tách khỏi `ai-daily:v1` của phần AI/Ops). Test và ví dụ chỉ dùng dữ liệu giả.
2. **Không đụng tới WorldQuant BRAIN.** Không kết nối, không tự động hóa, không scrape, và dự án cũng **không đọc tài liệu của BRAIN**. Mọi thứ liên quan BRAIN do bạn nhập tay (nhật ký) hoặc tự dán (bài học "Alpha trên BRAIN").
3. **Mọi đáp án số phải có mô phỏng kiểm chứng** (hoặc lý do miễn ghi rõ). Mô phỏng chỉ chứng minh đáp án số; không chứng minh gợi ý hay lời giải hợp lý, nên bài vẫn là `draft` cho tới khi bạn duyệt.
4. **Đề viết mới.** Xem [mục 10](#10-bản-quyền).
5. Xuất JSON thường xuyên: trình duyệt (đặc biệt Safari trên iOS) có thể xóa dữ liệu web khi lâu không dùng.

## 3. Bám lộ trình: `plan.yaml`

[`quant/plan.yaml`](../quant/plan.yaml) là nguồn duy nhất của lộ trình; trang `/quant`, tin Telegram và báo cáo tuần đều đọc từ đó. Cấu trúc (được kiểm bởi [`crawler/quant.py`](../crawler/quant.py)):

| Khóa | Nội dung |
| --- | --- |
| `start`, `end` | 2026-11-23 và 2027-05-23 |
| `phases[]` | `id`, `name`, `from`, `to`, `focus`: Nền tảng (tháng 1-2), Độ bền và đa dạng hóa (tháng 3-4), IQC và phỏng vấn (tháng 5-6) |
| `milestones[]` | `date` (có thể `null` cho ngày IQC chưa có lịch), `title`, `targets` (đếm được, ví dụ `probability_problems: 60`, `data_categories: 3`, `alpha_passed: 1`) |
| `weekly` | tuần mẫu theo thứ (`mon`...`sun`): `focus`, `items[]`, `minutes` |
| `months[]` | `id` (`2026-12`), `checklist[]`: **để trống cho bạn điền** |

Quy tắc tính (cài ở Python và TypeScript, đối chiếu bằng file golden):

- **Việc tối nay**: tuần mẫu của thứ hiện tại (giờ Việt Nam). Ngoài khoảng `start`-`end`: không có việc ("chưa bắt đầu" hoặc "đã kết thúc").
- **Giai đoạn hiện tại**: giai đoạn chứa ngày hôm nay; ngày đầu và ngày cuối thuộc giai đoạn đầu và cuối.
- **Mốc gần nhất**: mốc có ngày ≥ hôm nay, sớm nhất; mốc `date: null` bị bỏ qua; hết mốc thì "đã qua mọi mốc".
- **Tiến độ so với mốc**: so số bài xác suất đã làm (trong localStorage) với `targets.probability_problems`.
- **Checklist tháng**: mục do bạn điền vào `plan.yaml` (công khai); trạng thái tick nằm trong localStorage.

## 4. Bài xác suất

Mỗi bài một file `quant/problems/<slug>.md`:

```yaml
---
title: "Tên bài"
topic: conditional-bayes   # conditional-bayes | indicator-expectation | order-statistics | random-walk | martingale | markov-chain | brainteaser | statistics
difficulty: 2              # 1-5
target_minutes: 6
answer_value: 0.285714     # số (xác suất, kỳ vọng...), dùng để chấm mô phỏng
answer_expr: "2/7"         # dạng hiển thị: số hoặc biểu thức
status: draft              # draft | reviewed
sim: problems/<slug>_sim.py     # hoặc: sim_exempt: "lý do không mô phỏng được"
similar_to: ""             # tùy chọn: "cùng dạng với chương X của sách Y"
---
## Đề
## Gợi ý
## Lời giải
```

Giao diện: hiện **Đề** và đồng hồ đếm lên (so với `target_minutes`); **Gợi ý** và **Lời giải** chỉ hiện khi bấm; bạn tự chấm đúng/sai; bài sai vào hàng ôn SM-2 riêng của quant (khóa `ai-daily:quant:v1`, mã thẻ `qp:<slug>`, dùng lại [`sm2.ts`](../site/src/lib/sm2.ts)). Nút "xem mô phỏng" hiện code của script và kết quả trong `_results.json`.

Công thức hiển thị bằng KaTeX (cú pháp `$...$` và `$$...$$`).

## 5. Viết script mô phỏng

Hợp đồng của `quant/problems/<slug>_sim.py`:

```python
def simulate(rng, n):
    """Trả (ước_lượng, sai_số_chuẩn) của đáp án bằng n lần mô phỏng. rng là numpy.random.Generator đã gieo seed."""
```

- Ước lượng một **xác suất** thì sai số chuẩn là `sqrt(p̂(1-p̂)/n)`; ước lượng **kỳ vọng** thì `std/sqrt(n)`.
- `make verify-problems` chạy từng script với seed cố định theo `slug`, so `|ước lượng - answer_value| ≤ 4 × sai số chuẩn`, và fail nếu lệch hoặc nếu bài không có script lẫn lý do miễn. `--write` ghi `quant/problems/_results.json` (ước lượng, sai số chuẩn, `n`, `z`, thời gian).
- CI chạy lại và so với `_results.json` đã commit (seed cố định nên kết quả tái lập).
- Ngưỡng 4 sai số chuẩn: với seed cố định không có chuyện flaky, và một đáp án sai thực sự (sai lệch cỡ vài phần trăm) bị bắt vì `n` đủ lớn.

## 6. Thi thử

Đề 45 phút, 10 câu chọn từ kho. Trọng số mặc định (sẽ nằm trong `quant/mock.yaml`): chủ đề chính nhiều hơn, bài **từng làm sai hoặc thẻ SM-2 đang đến hạn nhân trọng số cao hơn**, bài chưa làm được ưu tiên hơn bài đã làm đúng. Chấm điểm, lưu lịch sử, biểu đồ điểm theo tuần. Mục tiêu từ tháng 4: đúng từ 7/10. Chưa có (bước Q4).

## 7. Nhật ký alpha

Form nhập tay sau mỗi buổi BRAIN: ý tưởng kinh tế (**bắt buộc điền trước**), biểu thức, settings, Sharpe, Fitness, Turnover, Drawdown, tương quan cao nhất, qua hay trượt và vì sao, lần sau thử gì, nhóm dữ liệu.

- **Quy tắc biến thể:** mỗi ý tưởng tối đa 3 biến thể; đến biến thể thứ 4 cùng gốc thì cảnh báo.
- **Thống kê:** số alpha đã thử và đã qua theo tuần; số nhóm dữ liệu đã dùng (đối chiếu mốc 3 nhóm).
- **Luyện trình bày:** chọn ngẫu nhiên một alpha đã qua, bấm giờ 2 phút để tự giải thích.
- **Lưu trữ:** chỉ localStorage; export JSON và CSV; import JSON. Nhắc xuất mỗi Chủ nhật, cảnh báo nếu quá 7 ngày chưa xuất. Chưa có (bước Q5).

## 8. Bài học quant, tin quant, thông báo

- **5 track bài học** dùng đúng template của dự án (`domain: quant` để không vào lịch AI/Ops): Xác suất cho phỏng vấn, Thống kê cho quant, Tài chính định lượng, Alpha trên BRAIN (khung bài để bạn tự dán, có chỗ cho link và ngày kiểm tra), Chuẩn bị phỏng vấn. Mỗi bài có "Đọc thêm", paper mới nhất xếp trước (gồm arXiv q-fin). Chưa có (bước Q6).
- **Tin quant:** arXiv q-fin (`ST`, `PM`, `TR`, `CP`), GitHub theo topic `quantitative-finance`, `algorithmic-trading`, `backtesting`, và RSS blog quant còn hoạt động; mục "Quant" trên Hôm nay và `/quant`. Mọi nguồn kiểm tra trước và ghi vào [sources.md](sources.md). Chưa có (bước Q7).
- **Telegram 19:30:** workflow lịch riêng (`27 12 * * *` UTC); nội dung từ `plan.yaml` và bài của ngày. Chưa có (bước Q8).
- **Báo cáo tuần:** đọc file export JSON ở `private/` (gitignore) nếu có. Chưa có (bước Q8).

## 9. Trạng thái các bước

| Bước | Nội dung | Trạng thái |
| --- | --- | --- |
| Q0 | tài liệu, luồng, ADR | **xong** |
| Q1 | `plan.yaml`, `/quant` | chưa |
| Q2 | khung bài xác suất, KaTeX, bộ mô phỏng, `make verify-problems`, SM-2 quant, 5 bài mẫu | chưa |
| Q3 | 55 bài còn lại (3 đợt) | chưa |
| Q4 | thi thử | chưa |
| Q5 | nhật ký alpha | chưa |
| Q6 | 5 bài học quant | chưa |
| Q7 | tin quant | chưa |
| Q8 | subagent, `/add-problem`, Telegram, báo cáo tuần, Playwright, README, CHANGELOG | chưa |

## 10. Bản quyền

- Đề phải **viết mới**: đặt tham số và bối cảnh riêng, không dùng lại câu chữ của nguồn nào. Các khái niệm kinh điển (Bayes, gambler's ruin, order statistics...) là kiến thức chung, nhưng câu hỏi, số liệu và lời giải là của dự án.
- Không chép đề từ sách có bản quyền (Zhou, *Heard on the Street*...). Nếu một bài cùng dạng với sách, chỉ ghi trong `similar_to`: "cùng dạng với chương X của sách Y".
- Khi duyệt, đọc lướt xem có bài nào trùng đề quen thuộc; nếu có, sửa số liệu hoặc bỏ.

## 11. Để sau và giới hạn

- Tin Telegram 19:30 không có tiến độ cá nhân (Actions không thấy localStorage).
- Báo cáo tuần chỉ có số liệu cá nhân khi bạn export JSON vào `private/`.
- Chưa kiểm chứng trên điện thoại thật (giống phần AI/Ops).
- Mô phỏng không kiểm lời giải/gợi ý, chỉ đáp án số.
