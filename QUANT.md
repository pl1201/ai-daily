# Bổ sung: Mục Quant – chuẩn bị WorldQuant

> **Cách dùng:** đặt file ở gốc repo với tên `QUANT.md`, rồi gõ cho Claude Code: "Đọc QUANT.md. Đây là phần bổ sung cho dự án đang làm. Làm đúng mục 2 'Cách làm'."

## 1. Bối cảnh

Dự án đang được xây theo đặc tả trước đó (bản tin Dev/AI và bài học AI/Ops mỗi ngày). Phần này chỉ thêm một mục Quant. Giữ nguyên mọi quy ước trong CLAUDE.md, cấu trúc thư mục và cách làm theo giai đoạn đang dùng.

Tôi đang ôn thi WorldQuant theo lộ trình 6 tháng (23/11/2026 – 23/5/2027), học buổi tối 1–2 giờ trên máy tính. Mục tiêu: qua bài test toán và xác suất có giờ, qua phỏng vấn về chính các alpha của tôi, và thi IQC 2027.

Mục Quant là một khu riêng ở /quant, bám sát lộ trình này.

## 2. Cách làm (bắt buộc)

1. **Đọc trước, đề xuất trước.** Đọc code và docs/ hiện có, rồi báo tôi:
   - phần Quant sẽ cắm vào đâu (thư mục, trang, workflow, schema),
   - cần sửa gì ở phần đã có,
   - xếp phần này vào giai đoạn nào (tôi đề xuất: ngay sau phần bài học AI/Ops).

   Chờ tôi duyệt rồi mới code.
2. **Tài liệu trước.** Thêm vào docs/flows.md hai luồng ở mục 4 (Mermaid), viết docs/quant.md.
3. **Làm từng bước nhỏ.** Mỗi bước: chạy test, cập nhật tài liệu, commit, tóm tắt cho tôi đã làm gì và cách tôi tự kiểm tra.
4. **Mâu thuẫn hoặc phụ thuộc.** Chỗ nào phần này mâu thuẫn với thiết kế hiện tại thì hỏi tôi. Mục nào cần tính năng dự án chưa có (Telegram, PWA, subagent…) thì bỏ qua và ghi vào danh sách "để sau".
5. **Không đụng tới WorldQuant BRAIN.** Không kết nối, không tự động hóa, không scrape. Mọi thứ liên quan BRAIN đều nhập tay.

## 3. Những phần cần xây

### 3.1 Kế hoạch và việc hôm nay

`quant/plan.yaml` chứa lộ trình, trang /quant đọc file này:

- Thời gian: 23/11/2026 – 23/5/2027.
- Ba giai đoạn: Nền tảng (tháng 1–2), Độ bền và đa dạng hóa (tháng 3–4), IQC và phỏng vấn (tháng 5–6).
- Mốc:
  - 20/12/2026: có alpha đầu tiên qua tiêu chí nộp và đã làm 60 bài xác suất
  - 17/1/2027: có alpha từ 3 nhóm dữ liệu
  - 14/3/2027: lập xong đội IQC
  - 23/5/2027: nộp đơn
  - Ngày IQC 2027: để trống, tôi điền khi có lịch
- Tuần mẫu: T2, T4 xác suất và thống kê; T3, T5 alpha trên BRAIN; T6 tài chính định lượng; T7 BRAIN 2 giờ; CN ôn lại tuần và đọc nhật ký alpha.
- Checklist từng tháng: để trống cho tôi điền.

Trang /quant hiện: việc tối nay theo tuần mẫu, giai đoạn hiện tại, đếm ngược tới mốc gần nhất, checklist tháng có tick, và tiến độ so với mốc (ví dụ "đã làm 34/60 bài xác suất").

### 3.2 Bài xác suất mỗi ngày

Mỗi bài một file `quant/problems/<slug>.md`: đề, gợi ý, lời giải, đáp án dạng số hoặc biểu thức, chủ đề, độ khó, thời gian mục tiêu, status (draft / reviewed).

Chủ đề: xác suất có điều kiện và Bayes, kỳ vọng và biến chỉ thị, order statistics, random walk, martingale, chuỗi Markov, brainteaser, thống kê (ước lượng, kiểm định, hồi quy).

Mỗi bài BẮT BUỘC có script mô phỏng Monte Carlo `quant/problems/<slug>_sim.py` kiểm chứng đáp án. CI chạy mọi script và fail nếu kết quả mô phỏng lệch đáp án quá ngưỡng thống kê hợp lý. Bài không mô phỏng được (chứng minh thuần) thì ghi rõ lý do trong front-matter.

Đề phải được viết MỚI. Không chép đề từ sách có bản quyền (Zhou, Heard on the Street…); chỉ được ghi "cùng dạng với chương X của sách Y".

Giao diện: hiện đề và đồng hồ; bấm mới hiện gợi ý, rồi lời giải; tôi tự chấm đúng hay sai; bài sai vào hàng ôn tập lặp lại ngắt quãng (SM-2) riêng của quant. Có nút "xem mô phỏng" hiện code và kết quả đã chạy sẵn trong CI.

Nội dung ban đầu: 60 bài, để status: draft cho tôi duyệt.

### 3.3 Chế độ thi thử

Đề 45 phút, 10 câu chọn ngẫu nhiên từ kho bài, có trọng số theo chủ đề và ưu tiên bài từng làm sai.

Chấm điểm, lưu lịch sử, vẽ biểu đồ điểm theo tuần. Mục tiêu từ tháng 4: đúng từ 7/10.

### 3.4 Bài học quant

Dùng đúng template bài học đang có trong dự án, thêm 5 track:

- **Xác suất cho phỏng vấn:** kỹ thuật giải nhanh (đối xứng, biến chỉ thị, điều kiện hóa, đệ quy).
- **Thống kê cho quant:** sai số chuẩn của Sharpe, kiểm định nhiều giả thuyết (Bonferroni, Holm, BH), Deflated Sharpe, PBO, overfitting trong backtest.
- **Tài chính định lượng:** alpha cắt ngang, mô hình nhân tố, fundamental law of active management, neutralization, turnover và chi phí, alpha decay.
- **Alpha trên BRAIN:** settings, toán tử, các số đo và tiêu chí nộp, tóm tắt từ tài liệu công khai của WorldQuant, có link nguồn và ngày kiểm tra.
- **Chuẩn bị phỏng vấn:** coding dạng bài quant bằng Python và C++, cách trình bày một alpha trong 2 phút.

Mỗi bài có mục "Đọc thêm", paper mới nhất xếp trước (gồm cả arXiv q-fin). Ban đầu viết 1 bài cho mỗi track.

### 3.5 Nhật ký alpha

Form nhập theo mẫu: ý tưởng kinh tế (bắt buộc điền trước), biểu thức, settings, Sharpe, Fitness, Turnover, Drawdown, tương quan cao nhất, qua hay trượt và vì sao, lần sau thử gì.

Nhắc quy tắc: mỗi ý tưởng tối đa 3 biến thể; đến biến thể thứ 4 cùng gốc thì hiện cảnh báo.

Thống kê: số alpha đã thử và đã qua theo tuần, số nhóm dữ liệu đã dùng (đối chiếu mốc "3 nhóm dữ liệu").

Chế độ "luyện trình bày": chọn ngẫu nhiên một alpha đã qua, bấm giờ 2 phút để tôi tự giải thích.

Chỉ lưu localStorage, export JSON và CSV. Không bao giờ đưa nhật ký alpha vào repo, vì repo public.

### 3.6 Tin quant

Thêm nguồn (kiểm tra tài liệu hiện hành, ghi vào docs/sources.md):

- arXiv q-fin.ST, q-fin.PM, q-fin.TR, q-fin.CP
- GitHub Search theo topic quantitative-finance, algorithmic-trading, backtesting
- RSS blog quant còn hoạt động; không scrape HTML

Mục "Quant" trên trang Hôm nay và trong /quant.

Thêm từ khóa quant vào config/interests.yaml: factor, alpha, backtest overfitting, market microstructure, portfolio construction…

## 4. Luồng cần vẽ thêm trong docs/flows.md

1. **Luồng ôn quant buổi tối:** mở /quant → xem việc tối nay → làm bài xác suất có đồng hồ → xem lời giải và mô phỏng → bài sai vào hàng ôn → ghi nhật ký alpha sau buổi BRAIN → tick checklist tháng.
2. **Luồng thêm bài xác suất mới:** viết đề và lời giải → viết script mô phỏng → CI chạy mô phỏng → review → tôi duyệt → bỏ nhãn draft.

## 5. Cắm vào phần đã có (bỏ qua mục nào dự án chưa có tính năng tương ứng)

- **Agent khi phát triển:** thêm subagent `quant-problem-writer` (viết bài mới kèm mô phỏng, luôn để draft); mở rộng subagent review để chạy mô phỏng khi kiểm tra lời giải; thêm slash command `/add-problem <chủ đề> <độ khó>`.
- **Thông báo:** thêm tin Telegram lúc 19:30 gồm việc WorldQuant tối nay và bài xác suất của ngày.
- **Dễ mở:** đường dẫn /quant, /quant/problem, /quant/mock, /quant/journal; phím tắt `q` sang mục Quant; PWA lưu offline bài xác suất của ngày.
- **Hiển thị công thức:** KaTeX.
- **CI và lệnh:** CI chạy toàn bộ script mô phỏng; thêm `make verify-problems`.
- **Báo cáo tuần:** thêm số bài xác suất đã làm, điểm thi thử, số alpha đã ghi.
- **Tài liệu:**
  - viết docs/quant.md: cách mục Quant bám lộ trình, định dạng bài, cách viết script mô phỏng, thi thử, nhật ký alpha, quy tắc bản quyền;
  - thêm mục mô phỏng Monte Carlo vào tài liệu "học từ chính dự án" (nếu đã có);
  - cập nhật README và CHANGELOG.

## 6. Kiểm thử

- Đọc plan.yaml ra đúng việc hôm nay và mốc gần nhất, kể cả ngày đầu và ngày cuối lộ trình.
- Chọn đề thi thử đúng trọng số; bài từng sai được ưu tiên.
- Mọi bài xác suất có script mô phỏng (hoặc lý do miễn) và mô phỏng khớp đáp án.
- SM-2 của quant tách biệt với flashcard AI/Ops.
- Playwright: làm một bài xác suất, làm một đề thi thử, ghi một mục nhật ký alpha, export rồi import lại.

## 7. Định nghĩa "xong" cho phần Quant

- /quant hiện đúng việc tối nay và mốc gần nhất theo lộ trình.
- 60 bài xác suất đều qua kiểm tra mô phỏng trong CI.
- Thi thử, nhật ký alpha và export/import chạy được trên điện thoại và máy tính.
- docs/quant.md đọc là hiểu cách dùng và cách thêm bài mới.
- Phần AI/Ops đang có không bị hỏng: toàn bộ test cũ vẫn xanh.
