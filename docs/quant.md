# Mục Quant: ôn thi WorldQuant

> Đặc tả gốc: [`QUANT.md`](../QUANT.md). Quyết định thiết kế: [ADR-0006](decisions/ADR-0006-quant-section.md). Luồng: [flows.md](flows.md) mục 4.7 và 4.8.
> **Trạng thái:** đã hiện thực Q0-Q8 (xem [mục 10](#10-trạng-thái-và-điều-chưa-kiểm-chứng)). Điều chưa kiểm chứng được ghi rõ ở đó.

## Mục lục

1. [Mục Quant làm gì](#1-mục-quant-làm-gì)
2. [Quy tắc bất di bất dịch](#2-quy-tắc-bất-di-bất-dịch)
3. [Bám lộ trình: `plan.yaml`](#3-bám-lộ-trình-planyaml)
4. [Bài xác suất](#4-bài-xác-suất)
5. [Viết script mô phỏng](#5-viết-script-mô-phỏng)
6. [Thi thử](#6-thi-thử)
7. [Nhật ký alpha](#7-nhật-ký-alpha)
8. [Bài học quant, tin quant, thông báo, báo cáo tuần](#8-bài-học-quant-tin-quant-thông-báo-báo-cáo-tuần)
   - [Thư viện alpha](#thư-viện-alpha-adr-0007)
   - [Giao diện học thuật](#giao-diện-học-thuật-adr-0007)
9. [Bản quyền](#9-bản-quyền)
10. [Trạng thái và điều chưa kiểm chứng](#10-trạng-thái-và-điều-chưa-kiểm-chứng)
11. [Để sau](#11-để-sau)

## 1. Mục Quant làm gì

Một khu riêng ở `/quant` cho lộ trình 6 tháng (23/11/2026 - 23/5/2027), học buổi tối 1-2 giờ trên máy tính. Mục tiêu: qua bài test toán và xác suất có giờ, qua phỏng vấn về chính các alpha của bạn, thi IQC 2027.

| Trang | Việc |
| --- | --- |
| `/quant` | việc tối nay theo tuần mẫu, giai đoạn hiện tại, đếm ngược tới mốc gần nhất, tiến độ so với mốc, bài đến hạn ôn, checklist tháng, tin quant mới, sao lưu |
| `/quant/problem` và `/quant/problem/<slug>` | kho 60 bài và bài của ngày: đề, đồng hồ, gợi ý, lời giải, "xem mô phỏng", tự chấm |
| `/quant/mock` | thi thử 45 phút, 10 câu, chấm tự động theo đáp án nhập, lịch sử và biểu đồ điểm theo tuần |
| `/quant/alpha` và `/quant/alpha/<slug>` | **thư viện alpha** (12 alpha): ý tưởng kinh tế, giải nghĩa biểu thức, dấu vân tay trên dữ liệu giả, biến thể gợi ý, ô Ghi chú BRAIN của bạn |
| `/quant/journal` | nhật ký alpha, quy tắc 3 biến thể, thống kê, luyện trình bày 2 phút, export JSON/CSV, import (nhận điền sẵn từ thư viện alpha) |
| `/tracks`, `/lesson/quant-...` | 5 track bài học quant (mỗi track 1 bài), không vào bài học hằng ngày |
| Hôm nay → mục **Quant** | tin quant: arXiv q-fin, repo GitHub, blog (tối đa 5 mục mỗi nguồn) |

Phím tắt `q` (máy tính) đi tới `/quant` từ mọi trang. Trên điện thoại "Quant" nằm trên thanh điều hướng; "Đã lưu" chuyển xuống chân trang.

## 2. Quy tắc bất di bất dịch

1. **Dữ liệu cá nhân không vào repo.** Repo là public. Tiến độ, thẻ ôn tập, điểm thi thử, checklist đã tick và **nhật ký alpha** chỉ nằm trong localStorage khóa `ai-daily:quant:v1` (tách khỏi `ai-daily:v1` của phần AI/Ops). File export đặt trong `private/` (gitignore, có test bằng `git check-ignore`). Test và ví dụ chỉ dùng dữ liệu giả.
2. **Không đụng tới WorldQuant BRAIN.** Không kết nối, không tự động hóa, không scrape, và dự án cũng **không đọc tài liệu của BRAIN**; thậm chí công cụ kiểm link bỏ qua mọi link tới `worldquant.com` và `worldquantbrain.com`. Mọi thứ liên quan BRAIN do bạn nhập tay (nhật ký) hoặc tự dán (bài học "Alpha trên BRAIN" là khung trống).
3. **Mọi đáp án số có mô phỏng kiểm chứng** (hoặc `sim_exempt` kèm lý do). Mô phỏng chỉ chứng minh đáp án số; không chứng minh gợi ý hay lời giải hợp lý, nên bài vẫn là `draft` cho tới khi bạn duyệt.
4. **Đề viết mới**, xem [mục 9](#9-bản-quyền).
5. **Sao lưu:** trình duyệt (nhất là Safari trên iPhone) có thể xóa dữ liệu web. Trang nhắc xuất JSON mỗi Chủ nhật và cảnh báo khi quá 7 ngày chưa xuất.

## 3. Bám lộ trình: `plan.yaml`

[`quant/plan.yaml`](../quant/plan.yaml) là nguồn duy nhất của lộ trình; trang `/quant`, tin Telegram và thi thử đều đọc từ đó. Cấu trúc (kiểm bởi [`crawler/quant.py`](../crawler/quant.py), `make quant-lint`):

| Khóa | Nội dung |
| --- | --- |
| `start`, `end` | 2026-11-23 và 2027-05-23 |
| `phases[]` | `id`, `name`, `from`, `to`, `focus`: Nền tảng (đến 22/1/2027), Độ bền và đa dạng hóa (đến 22/3/2027), IQC và phỏng vấn; phải liền nhau, phủ từ `start` đến `end` |
| `milestones[]` | `date` (có thể `null` cho ngày IQC chưa có lịch), `title`, `targets` (`probability_problems`, `alpha_passed`, `data_categories`) |
| `mock` | số phút, số câu, mục tiêu điểm và ngày áp dụng, `topic_weights`, `wrong_boost`, `due_boost`, `unseen_boost` |
| `weekly` | tuần mẫu theo thứ (`mon`...`sun`): `focus`, `items[]`, `minutes` |
| `months[]` | `id` (`YYYY-MM`), `checklist[]`: **để trống cho bạn điền** |

Quy tắc tính (cài ở Python và TypeScript, đối chiếu bằng `tests/golden/quant_plan.json`; sinh lại bằng `uv run python -m crawler.quant --golden`):

- **Việc tối nay**: tuần mẫu của thứ hiện tại (giờ Việt Nam). Trước `start`: "Chưa bắt đầu"; sau `end`: "Đã kết thúc".
- **Giai đoạn hiện tại**: giai đoạn chứa ngày hôm nay (ngày đầu và ngày cuối thuộc giai đoạn đầu và cuối).
- **Mốc gần nhất**: mốc có ngày ≥ hôm nay, sớm nhất (đúng ngày mốc vẫn tính, hiện "Hôm nay"); mốc `date: null` bị bỏ qua; hết mốc thì "Đã qua mọi mốc".
- **Tiến độ so với mốc**: "đã làm 34/60 bài xác suất" lấy đích từ mốc gần nhất có mục tiêu tương ứng; alpha qua và nhóm dữ liệu lấy từ nhật ký.
- **Bài xác suất của ngày**: kho sắp theo slug, xoay vòng theo số ngày kể từ `start`.

## 4. Bài xác suất

Kho hiện có **60 bài** (8 chủ đề: xác suất có điều kiện và Bayes 8, kỳ vọng và biến chỉ thị 8, order statistics 7, random walk 8, martingale 7, chuỗi Markov 8, brainteaser 7, thống kê 7). Mỗi bài hai file: `quant/problems/<slug>.md` và `<slug>_sim.py`.

```yaml
---
title: "Tên bài"
topic: conditional-bayes   # 8 chủ đề ở trên
difficulty: 2              # 1-5
target_minutes: 6          # 2-30
answer_value: 0.285714     # số, dùng để chấm mô phỏng và thi thử
answer_expr: "2/7"         # dạng hiển thị
status: draft              # draft | reviewed (reviewed cần last_verified)
sim_exempt: "lý do"        # chỉ khi KHÔNG có <slug>_sim.py; có cả hai là lỗi
similar_to: "Cùng dạng với chương X của sách Y"   # tùy chọn, chỉ đúng dạng này
---
## Đề
## Gợi ý
## Lời giải
```

`make quant-lint` (và `make lint`, CI) kiểm: đủ 3 mục đúng thứ tự, độ dài tối thiểu, có script hoặc lý do miễn, không có script mồ côi, không trùng tiêu đề, `similar_to` đúng dạng.

Giao diện: hiện **Đề** và đồng hồ đếm lên (so với `target_minutes`); **Gợi ý** và **Lời giải** chỉ hiện khi bấm (xem lời giải thì dừng đồng hồ); bạn tự chấm đúng/sai; bài sai vào hàng ôn SM-2 riêng của quant (thẻ `qp:<slug>`, dùng lại `sm2.ts`, **đến hạn ngày hôm sau**). Nút "Xem mô phỏng" hiện code và kết quả CI đã commit. Công thức hiển thị bằng KaTeX (`$...$`, `$$...$$`; số thập phân trong công thức viết `0{,}5`).

Trang `/quant/problem/<slug>` tách ba mục bằng plugin rehype [`rehype-problem-sections.mjs`](../site/plugins/rehype-problem-sections.mjs); gợi ý và lời giải có `hidden` trong HTML.

## 5. Viết script mô phỏng

Hợp đồng của `quant/problems/<slug>_sim.py`:

```python
import numpy as np

N = 400_000  # tùy chọn: số lần mô phỏng (mặc định 400.000)


def simulate(rng, n):
    """Trả (ước lượng, sai số chuẩn). rng là numpy.random.Generator đã gieo seed theo slug."""
    hits = rng.random(n) < 0.25
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / n))
```

- Ước lượng một **xác suất** thì sai số chuẩn là $\sqrt{\hat p(1-\hat p)/n}$; ước lượng **kỳ vọng** thì `std/sqrt(n)`; xác suất **có điều kiện** thì tính trên phần mẫu được giữ lại.
- Mô phỏng phải chạy *đúng quá trình trong đề*, không chỉ tính lại công thức của lời giải.
- `make verify-problems` chạy từng script với seed cố định theo slug và fail nếu |ước lượng − đáp án| > **4 sai số chuẩn**, hoặc nếu mô phỏng "quá thô" (sai số chuẩn > 2% đáp án, hoặc > 0,005 khi đáp án bằng 0). Điều kiện thứ hai bảo đảm đáp án sai vài phần trăm cũng bị bắt (có test cố ý đổi đáp án 0,25 thành 0,26).
- `make verify-problems ARGS=--write` ghi [`quant/problems/_results.json`](../quant/problems/_results.json). CI chạy lại và so: đáp án đổi mà chưa ghi lại, bài bị xóa còn trong file, hoặc ước lượng lệch xa đều là lỗi. `ARGS="--only slug"` chạy một bài.
- Cả 60 bài chạy xong trong khoảng 10 giây trên máy phát triển.

Thêm bài mới: `/add-problem <chủ đề> <độ khó>` (subagent `quant-problem-writer` viết, `lesson-reviewer` đọc độc lập, bạn duyệt).

## 6. Thi thử

Đề 45 phút, 10 câu chọn từ kho bằng lấy mẫu có trọng số, không lặp: trọng số = `topic_weights[chủ đề]` × `wrong_boost` (bài lần làm gần nhất sai hoặc thẻ SM-2 chưa thuộc) × `due_boost` (thẻ đến hạn ôn hôm nay) × `unseen_boost` (chưa làm lần nào); cấu hình trong mục `mock` của `plan.yaml`. Bạn nhập đáp án số hoặc phân số (`2/7`, `0,25`, `25%`); chấm đúng nếu lệch không quá 0,5% hoặc 0,0005; có thể tick "tính là đúng" nếu viết khác dạng. Hết giờ thì tự nộp; tải lại trang giữa chừng thì đề và đáp án đã nhập vẫn còn (sessionStorage). Lưu kết quả: câu sai vào hàng ôn, điểm vào lịch sử và biểu đồ theo tuần (tuần bắt đầu thứ Hai) có vạch mục tiêu. Mục tiêu từ 1/4/2027: đúng từ 7/10.

## 7. Nhật ký alpha

Form nhập tay sau mỗi buổi BRAIN: ý tưởng kinh tế (**bắt buộc điền trước**), biểu thức, settings, nhóm dữ liệu, Sharpe, Fitness, Turnover, Drawdown, tương quan cao nhất, qua hay trượt và vì sao, lần sau thử gì.

- **Quy tắc biến thể:** mỗi ý tưởng tối đa 3 biến thể (so khớp không phân biệt hoa thường và khoảng trắng); đến biến thể thứ 4 thì hiện cảnh báo và phải bấm lần nữa để ghi.
- **Thống kê:** số alpha đã thử và đã qua theo tuần; số ý tưởng; số nhóm dữ liệu đã có alpha qua (đối chiếu mốc 3 nhóm).
- **Luyện trình bày:** chọn ngẫu nhiên một alpha đã qua, bấm giờ 2 phút.
- **Lưu trữ:** chỉ localStorage; export JSON (khôi phục được) và CSV (BOM cho Excel, chống công thức CSV: ô bắt đầu bằng `=`, `+`, `-`, `@` được thêm dấu nháy); import JSON.

## 8. Bài học quant, tin quant, thông báo, báo cáo tuần

- **5 track bài học** (mỗi track 1 bài, đều `draft`, đã chạy `make lessons-run`): Xác suất cho phỏng vấn, Thống kê cho quant, Tài chính định lượng, Alpha trên BRAIN (**khung trống để bạn tự điền**, có ví dụ trên dữ liệu giả và ghi rõ không đọc BRAIN), Chuẩn bị phỏng vấn. Track `quant-*` không vào lịch bài học hằng ngày (`ALL_TRACKS` ≠ `TRACKS` trong `lessons.py` và `schedule.ts`); có test bảo đảm.
- **Tin quant:** arXiv q-fin (ST, PM, TR, CP; API bị chặn 403 nên dùng feed chính thức dự phòng), GitHub topic `quantitative-finance`, `algorithmic-trading`, `backtesting`, và 3 blog (Quantocracy, Quantpedia, QuantInsti). Danh sách đã kiểm tra, lý do bỏ những nguồn khác: [sources.md](sources.md). Tin xuất hiện ở mục "Quant" trên Hôm nay (`sections.quant`, tùy chọn) và trên `/quant`. Các mục quant không lặp lại ngày hôm sau.
- **Telegram 19:27 giờ VN:** workflow `quant-evening` (`27 12 * * *` UTC); chỉ từ `plan.yaml` và kho bài (việc tối nay, bài của ngày, mốc gần nhất); không có tiến độ cá nhân. Xem trước bằng `make quant-evening`.
- **Báo cáo tuần:** `/weekly-report` gọi `make quant-report` (đọc file export mới nhất trong `private/`): số bài làm trong tuần, điểm thi thử, số alpha đã ghi/đã qua; chỉ in số lượng, không in nội dung alpha.
- **PWA:** bài xác suất của ngày được đăng ký để lưu offline.

### Thư viện alpha (ADR-0007)

12 alpha thuộc 6 họ (đảo chiều, động lượng, biến động, khe hở và trong ngày, khối lượng, thanh khoản), mỗi alpha một file `quant/alphas/<slug>.md`: front-matter (biểu thức, chân trời, tối đa 3 biến thể gợi ý, tài liệu tham khảo) và 3 mục **Ý tưởng kinh tế**, **Giải nghĩa biểu thức**, **Khi nào hỏng**.

- **Nguồn:** alpha do dự án **tự viết** từ ý tưởng phổ biến. **Không chép 101 công thức của bài *101 Formulaic Alphas*** (arXiv:1601.00991): Phụ lục B của bài ghi WorldQuant giữ bản quyền các công thức. Bài đó chỉ được dẫn link. Không đọc, không scrape BRAIN; toán tử do dự án tự định nghĩa (`crawler/alpha_ops.py`, giải thích ở `quant/alphas/operators.yaml`), cú pháp BRAIN có thể khác nên mỗi trang có ô **Ghi chú BRAIN** để bạn tự đối chiếu (localStorage, nằm trong file export, không lên repo).
- **Biểu thức chạy thật:** `crawler/alpha_lab.py` duyệt cây cú pháp (chỉ cho phép số, đầu vào, toán tử đã đăng ký, `+ - * / **` và so sánh; không gọi hàm lạ, không truy cập thuộc tính) rồi tính trên dữ liệu giả. Có test: biểu thức nguy hiểm bị từ chối, không rò rỉ dữ liệu tương lai (đổi dữ liệu sau ngày t không đổi alpha tại t), mọi toán tử đều có giải thích.
- **Dấu vân tay** (`make alpha-lab`, `ARGS=--write` để ghi `quant/alphas/_fingerprints.json`; CI chạy lại và so): trên hai bảng **giả** (1000 ngày × 200 mã): một bước đi ngẫu nhiên thuần (Sharpe ở đây là nhiễu) và một bảng cài sẵn hiệu ứng đảo chiều (họ Đảo chiều thắng, họ Động lượng thua). Đo turnover, Sharpe năm hóa gộp (trễ 1 ngày), IC và ma trận tương quan giữa các alpha. Chỉ minh họa cơ chế, không phải kết quả đầu tư.
- **Quy tắc 3 biến thể** áp dụng ngay trong lint; mọi alpha `draft`.

### Giao diện học thuật (ADR-0007)

Toàn site đổi diện mạo bằng token CSS ở `site/src/styles/academic.css` (nạp cuối): chữ có chân Source Serif 4 tự host (có bộ ký tự tiếng Việt, không gọi bên thứ ba), nền giấy, đầu trang kiểu tạp chí (đường kẻ đôi, điều hướng gạch chân), đường kẻ mảnh thay cho thẻ nổi, bảng kiểu booktabs có chú thích "Bảng n.", khối **Tóm tắt** ở đầu bài học và alpha (plugin `rehype-lesson-structure.mjs`), tiêu đề mục tự đánh số, biểu thức đánh số (n), danh mục **Tài liệu tham khảo** đánh số [n] (trước đây là "Đọc thêm"), từ khóa, chế độ tối, và định dạng in/PDF chỉ giữ nội dung (link hiện URL). Không đổi URL hay dữ liệu.

### Buổi học tối dẫn đường, duyệt nội dung, đồng bộ (ADR-0008)

- **`/quant/session`:** danh sách bước theo thứ trong tuần mẫu, đứng đầu luôn là ôn bài đến hạn. Bước tự nhận biết xong từ dữ liệu thật (đã làm bài của ngày, đã ghi nhật ký, đã xuất sao lưu); bước còn lại bạn tự tick (lưu theo ngày). Có đồng hồ, thanh tiến độ và bản tổng kết cuối buổi. Nút "Bắt đầu buổi học tối nay" ở đầu `/quant`.
- **`/duyet` (Duyệt nội dung):** liệt kê 107 bản nháp (35 bài học, 60 bài xác suất, 12 alpha), mỗi mục có 3-4 tiêu chí để bạn tick; đủ tiêu chí thì trang sinh lệnh `make approve ARGS="loại:tên ..."`. **Chỉ lệnh do chính bạn chạy** mới đổi `draft` thành `reviewed` (kèm `last_verified`, lint lại, lỗi thì hoàn tác); không có "duyệt tất cả". Trang không sửa file nào.
- **Đồng bộ Gist** (Cài đặt): sao lưu và gộp tiến độ AI/Ops lẫn Quant giữa các thiết bị qua một Gist của bạn, **mã hóa trong trình duyệt** (PBKDF2 → AES-GCM). Gộp theo hợp, không mất dữ liệu của máy nào; giới hạn: xóa không lan truyền. Token và cụm mật khẩu mặc định chỉ ở tab đang mở, không bao giờ nằm trong file xuất.
- **Sức khỏe:** thanh cảnh báo khi dữ liệu cũ hơn 30 giờ, đếm ngày lỗi liên tiếp của từng nguồn (/status, tin Telegram từ 3 ngày), `make health`.

## 9. Bản quyền

- Đề phải **viết mới**: đặt tham số và bối cảnh riêng, không dùng lại câu chữ của nguồn nào. Các khái niệm kinh điển (Bayes, người chơi phá sản, order statistics, Pólya...) là kiến thức chung, nhưng câu hỏi, số liệu và lời giải là của dự án.
- Không chép đề từ sách có bản quyền (Zhou, *Heard on the Street*...). Nếu một bài cùng dạng với sách, chỉ ghi trong `similar_to`: "Cùng dạng với chương X của sách Y"; lint từ chối mọi dạng khác. (Hiện chưa bài nào dùng `similar_to`.)
- Khi duyệt, đọc lướt xem có bài nào trùng đề quen thuộc; nếu có, sửa số liệu hoặc bỏ.

## 10. Trạng thái và điều chưa kiểm chứng

| Bước | Nội dung | Trạng thái |
| --- | --- | --- |
| Q0 | tài liệu, luồng, ADR | xong |
| Q1 | `plan.yaml`, `/quant`, điều hướng, phím `q` | xong |
| Q2 | khung bài xác suất, KaTeX, bộ mô phỏng, `make verify-problems`, SM-2 quant | xong |
| Q3 | 60 bài xác suất, đều `draft` | xong (cần bạn duyệt) |
| Q4 | thi thử | xong |
| Q5 | nhật ký alpha, export/import | xong |
| Q6 | 5 bài học quant | xong (đều `draft`) |
| Q7 | tin quant | xong |
| Q8 | subagent, `/add-problem`, Telegram, báo cáo tuần, Playwright, tài liệu | xong |

**Đã kiểm chứng thật (2026-12-02, GitHub Actions):** CI xanh (python, site, e2e); `daily` chạy thành công với 6 nguồn quant (arXiv q-fin qua feed dự phòng, GitHub 3 topic, 3 blog) cho 15 tin quant từ 5 nguồn; `quant-evening` chạy thành công (bỏ qua gửi vì chưa có secret); site phục vụ `/quant` và các bài xác suất.

**Chưa kiểm chứng (đừng coi là đã chạy):** đồng bộ Gist với GitHub thật (mới có test với fetch giả; CORS đã kiểm), lần chạy cron theo lịch đầu tiên (`gh run list --event schedule` hiện rỗng), gửi Telegram 19:27 thật (chưa có secret trên máy này); cron `quant-evening` chạy thật nhiều ngày; dùng trên iPhone/Android thật (đã kiểm bằng giả lập Pixel 5); xóa dữ liệu trình duyệt trên Safari. Bài xác suất và bài học chưa được chủ dự án duyệt. Hai nguồn trong bài thống kê (SSRN, cppreference) chặn bot nên link chưa được kiểm tự động.

## 11. Để sau

- Tin Telegram không có tiến độ cá nhân (Actions không thấy localStorage).
- Chưa có bài `reviewed` nào; chưa có `similar_to` nào.
- Chưa có thêm bài học quant ngoài 1 bài mỗi track.
- Thư viện alpha chỉ có 12 alpha giá-khối lượng trên dữ liệu giả; chưa có alpha cơ bản (fundamental) hay dữ liệu thị trường thật (dự án không có nguồn dữ liệu giá miễn phí đã kiểm chứng cho việc này).
- Đồng bộ dữ liệu giữa các thiết bị: chỉ qua export/import thủ công (không backend, theo ADR-0001).
