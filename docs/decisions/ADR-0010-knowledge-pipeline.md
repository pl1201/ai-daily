# ADR-0010: Đường ống tri thức (agent thật, gộp trùng ngữ nghĩa, knowledge graph, đánh giá xếp hạng)

- Trạng thái: **Chấp nhận** (2026-12-06), hiện thực dần theo các bước ở mục "Thứ tự"
- Liên quan: [ADR-0002](ADR-0002-agent-provider.md) (agent chỉ chạy local), [agent.md](../agent.md), [sources.md](../sources.md)

## Bối cảnh

Chủ dự án muốn biến site thành một dự án ML có đo lường: (1) agent biên tập với model thật, (2) gộp tin trùng bằng embedding, (3) trích xuất tri thức thành knowledge graph và báo cáo tuần có trích dẫn, (4) đánh giá thuật toán xếp hạng, (5) số liệu vận hành. Máy phát triển có RTX 5060 Laptop 8 GB (kiểm 2026-12-06), chưa cài Ollama. Runner GitHub Actions không có GPU.

## Quyết định

| # | Chủ đề | Quyết định | Lý do |
| --- | --- | --- | --- |
| 1 | Nơi chạy | Crawl hằng ngày và embedding nhỏ chạy CPU trên Actions. Mọi thứ cần LLM (agent biên tập, trích xuất) chạy **theo lô trên máy chủ dự án** mỗi tuần, rồi commit kết quả | Actions không có GPU; ADR-0002 đã chọn agent local |
| 2 | Abstract | Lưu **abstract đầy đủ** của các paper được chọn vào bản tin (paper AI và arXiv q-fin) ở `abstracts/YYYY-MM.jsonl`, commit vào repo | điều khoản arXiv cho phép lưu và dùng metadata (docs/sources.md); việc 3 cần abstract đầy đủ, hiện bản tin chỉ giữ 2 câu. Chỉ lưu paper đã vào bản tin (khoảng 60-70 mỗi ngày) để repo không phình |
| 3 | README repo | Lấy qua GitHub API **khi chạy theo lô trên máy**, **không commit toàn văn** README (bản quyền khác nhau theo repo). Chỉ commit thực thể đã trích kèm trích dẫn ngắn và link | quy tắc dự án: không chép toàn văn nội dung có bản quyền |
| 4 | Nhãn tay | Nhãn đánh giá (đáng đọc, trùng hay không, thực thể) do chủ dự án gán trên trang gán nhãn của site, xuất JSON rồi commit ở `eval/labels/` | nhãn là đánh giá về nội dung công khai, cần để số liệu tái lập được |
| 5 | Model | Trước khi dùng một model (Qwen, BGE...), kiểm giấy phép và ghi vào `docs/sources.md` | quy tắc "kiểm tra trước khi dùng" |
| 6 | Số liệu vận hành | Tính từ chính các file `data/` (trạng thái từng nguồn, ngày bị thiếu, độ trễ của lượt chạy theo lịch) và hiện ở `/status` | không tốn công, tự tích lũy |

## Thứ tự

1. Lưu abstract; số liệu vận hành (bước này).
2. Agent biên tập với Ollama; mở rộng bộ chấm tay lên ~100 mục.
3. Trích xuất tri thức và knowledge graph, báo cáo tuần có trích dẫn (khi có khoảng 2 tuần abstract).
4. Gộp trùng ngữ nghĩa và đánh giá xếp hạng (khi đủ 2-3 tuần dữ liệu để gán nhãn).

## Hệ quả

- Repo lớn thêm khoảng 2-3 MB mỗi tháng vì abstract.
- Mọi số liệu đánh giá (F1, nDCG, precision/recall) phải kèm khoảng tin cậy bootstrap và số mẫu; không nói "tốt hơn" khi khoảng tin cậy chồng nhau.
