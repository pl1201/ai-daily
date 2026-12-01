# ADR-0003: Chọn và bỏ nguồn tin

- Trạng thái: **Chấp nhận** (2026-12-01)

## Bối cảnh

SPEC mục 6 liệt kê nguồn dự kiến và quy tắc: nguồn không có RSS thì bỏ; không scrape HTML. Đã gọi thử từng endpoint ngày 2026-12-01
(chi tiết trong [sources.md](../sources.md)).

## Quyết định

**Giữ:** Hacker News (Algolia), Lobsters, dev.to, GitHub Search, arXiv, HF Daily Papers, và RSS của OpenAI, Google DeepMind,
Google Research, Google AI blog, Hugging Face, PyTorch, Mistral, NVIDIA Developer, Meta Engineering (ML), AWS ML.

**Bỏ:** Anthropic (RSS 404; feed bên thứ ba là scrape), Meta AI blog (404), Microsoft AI blog (410), HF Papers RSS (401).

**Thứ tự triển khai:** Giai đoạn 1 chỉ làm Hacker News và GitHub; mọi nguồn còn lại vào Giai đoạn 2.

**HN:** dùng Algolia (một request lọc theo thời gian và điểm); Firebase chỉ là dự phòng vì cần ~500 request để xếp theo điểm.

**HF Daily Papers:** giữ nhưng gắn cờ rủi ro, vì endpoint không có trong tài liệu chính thức. Adapter phải bỏ qua êm khi trường đổi hoặc endpoint biến mất.

## Hệ quả

- Thiếu tiếng nói của Anthropic trong mục Tin AI; chấp nhận. Thêm lại khi có RSS chính thức qua `/add-source anthropic`.
- Mỗi nguồn là một dòng trong `config/sources.yaml`, bật/tắt không cần sửa code.
- Mỗi lần thêm nguồn: cập nhật `docs/sources.md` trước, kèm ngày kiểm tra.
