# Nguồn dữ liệu và dịch vụ bên ngoài

> Ngày kiểm tra: **2026-12-01**. Mỗi dòng ghi cách đã kiểm tra: **[doc]** = đọc tài liệu chính thức,
> **[live]** = gọi thử endpoint thật (HTTP 200, xem cấu trúc dữ liệu), **[sum]** = chỉ có bản tóm tắt
> của công cụ đọc trang, cần xác minh lại khi code.
> Chạy lại việc kiểm tra bằng subagent `source-scout` (Giai đoạn 3) hoặc `/add-source`.

## Mục lục

1. [Bảng nguồn tin](#1-bảng-nguồn-tin)
2. [Dịch vụ hạ tầng và thông báo](#2-dịch-vụ-hạ-tầng-và-thông-báo)
3. [Nguồn bị bỏ và lý do](#3-nguồn-bị-bỏ-và-lý-do)
4. [Ngân sách request mỗi ngày](#4-ngân-sách-request-mỗi-ngày)
5. [Việc cần xác minh lại khi code](#5-việc-cần-xác-minh-lại-khi-code)

## 1. Bảng nguồn tin

| Nguồn | Endpoint | Xác thực | Giới hạn | Điều khoản liên quan | Kiểm tra | Adapter |
| --- | --- | --- | --- | --- | --- | --- |
| Hacker News (Algolia) | `https://hn.algolia.com/api/v1/search?tags=story&numericFilters=created_at_i>{ts},points>{n}&hitsPerPage=50` | Không | Không có số chính thức trên trang đọc được; tài liệu bên thứ ba nêu ~10.000 req/giờ/IP. Ta dùng ≤ 2 req/ngày | Không thấy điều khoản riêng cho API công khai | [live] 200, trường: `title,url,points,num_comments,created_at_i,objectID` | `adapters/hackernews.py` |
| Hacker News (Firebase, dự phòng) | `https://hacker-news.firebaseio.com/v0/topstories.json`, `/v0/item/{id}.json` | Không | "There is currently no rate limit." | Repo MIT, không có điều khoản API | [doc] [live] 200 | dự phòng của `hackernews.py` |
| Lobsters | `https://lobste.rs/t/{tag}.rss` (đã thử `/rss` và `/t/ai.rss`) | Không | Không thấy quy định; ta dùng ≤ 3 req/ngày | Trang `/about` xác nhận RSS theo tag công khai; không nói gì về bot | [doc] [live] 200 `application/rss+xml` | `adapters/lobsters.py` |
| dev.to (Forem API v1) | `https://dev.to/api/articles?tag={tag}&top=1&per_page=30` | Không để đọc | Không tìm thấy số chính thức (coi là "chưa rõ", không phải "không có"); ta dùng ≤ 4 req/ngày | Mặc định của Forem | [doc] [live] 200 | `adapters/devto.py` |
| GitHub Search API | `https://api.github.com/search/repositories?q=topic:{t}+created:>{date}&sort=stars&order=desc&per_page=30` | `GITHUB_TOKEN` của Actions | **30 req/phút** có token (10/phút không token); `GITHUB_TOKEN` **1.000 req/giờ/repo**; tối đa 1.000 kết quả/truy vấn; secondary: ≤ 100 request đồng thời, ≤ 900 điểm/phút | Điều khoản GitHub API | [doc] [live] 200, trường: `full_name,html_url,description,stargazers_count,topics,created_at,pushed_at,language` | `adapters/github.py` |
| arXiv API | `https://export.arxiv.org/api/query?search_query=cat:cs.CL+OR+cat:cs.LG+OR+cat:cs.AI&sortBy=submittedDate&sortOrder=descending&max_results=100` | Không | **≤ 1 request / 3 giây, một kết nối tại một thời điểm**, tính chung mọi máy của ta; `max_results` ≤ 30.000; "no need to call more than once a day for the same query" | Cho phép lưu và dùng metadata; **cấm lưu và phục vụ PDF/nguồn**; không yêu cầu ghi công; không được tự nhận là arXiv bảo trợ | [doc] [live] 200 Atom | `adapters/arxiv.py` |
| arXiv (feed dự phòng) | `https://rss.arxiv.org/atom/cs.CL+cs.LG+cs.AI` | Không | Cùng luật arXiv (≤ 1 request / 3 giây); feed cập nhật mỗi ngày lúc nửa đêm giờ miền Đông Mỹ; ~3,5 MB, ~600 mục `new` mỗi ngày | Cùng điều khoản arXiv | [doc] `info.arxiv.org/help/rss.html` · [live] 200 `application/atom+xml` 2026-12-02. Chỉ dùng khi API lỗi | `adapters/arxiv.py` (`_fetch_feed`) |
| arXiv (lưu abstract, ADR-0010) | không thêm request: lấy từ chính phản hồi API/feed ở trên | — | — | Abstract là metadata nên được lưu và dùng; chỉ lưu paper đã vào bản tin, ở `abstracts/YYYY-MM.jsonl` | [doc] như dòng arXiv API | `crawler/abstracts.py` |
| Hugging Face Daily Papers | `https://huggingface.co/api/daily_papers?limit=50` | Không | Ẩn danh: **500 req / 5 phút / IP** (header `RateLimit` xác nhận); 429 khi vượt | Điều khoản HF không có mục về tự động hóa | [live] 200, trường: `paper.{id,title,summary,upvotes,githubRepo,publishedAt}`. **Endpoint không có trong tài liệu Hub chính thức** → rủi ro đổi không báo trước | `adapters/hf_papers.py` |
| OpenAI News | `https://openai.com/news/rss.xml` | Không | Chưa rõ; ≤ 1 req/ngày. Feed ~870 KB, chỉ đọc N mục đầu | — | [live] 200 | `adapters/rss.py` (cấu hình) |
| Google DeepMind | `https://deepmind.google/blog/rss.xml` | Không | như trên | — | [live] 200 | `adapters/rss.py` |
| Google Research | `https://research.google/blog/rss/` | Không | như trên | — | [live] 200 | `adapters/rss.py` |
| Google AI blog | `https://blog.google/technology/ai/rss/` | Không | như trên | — | [live] 200 | `adapters/rss.py` |
| Hugging Face Blog | `https://huggingface.co/blog/feed.xml` | Không | như trên; feed ~270 KB | — | [live] 200 | `adapters/rss.py` |
| PyTorch Blog | `https://pytorch.org/blog/feed.xml` | Không | như trên | — | [live] 200 | `adapters/rss.py` |
| Mistral | `https://mistral.ai/rss.xml` | Không | như trên | — | [live] 200 (`text/plain` nhưng là RSS hợp lệ) | `adapters/rss.py` |
| NVIDIA Developer Blog | `https://developer.nvidia.com/blog/feed/` | Không | như trên; feed ~770 KB (Atom) | — | [live] 200 | `adapters/rss.py` |
| Meta Engineering (ML) | `https://engineering.fb.com/category/ml-applications/feed/` | Không | như trên | — | [live] 200 | `adapters/rss.py` |
| AWS ML Blog | `https://aws.amazon.com/blogs/machine-learning/feed/` | Không | như trên | — | [live] 200 | `adapters/rss.py` |

### Nguồn Quant (mục "Quant" trên Hôm nay và /quant; ADR-0006)

Ngày kiểm tra **2026-12-02**. Cùng quy ước chung như trên. Dự án **không gọi WorldQuant BRAIN** ở bất kỳ nguồn nào.

| Nguồn | Endpoint | Xác thực | Giới hạn | Điều khoản liên quan | Kiểm tra | Adapter |
| --- | --- | --- | --- | --- | --- | --- |
| arXiv q-fin (API) | `https://export.arxiv.org/api/query?search_query=cat:q-fin.ST+OR+cat:q-fin.PM+OR+cat:q-fin.TR+OR+cat:q-fin.CP&sortBy=submittedDate&sortOrder=descending&max_results=100` | Không | Cùng luật arXiv (≤ 1 request / 3 giây, tính chung với truy vấn cs.\*; adapter tự chờ giữa hai lần gọi). Category: ST = Statistical Finance, PM = Portfolio Management, TR = Trading and Market Microstructure, CP = Computational Finance | Cùng điều khoản arXiv (chỉ metadata, không PDF) | [doc] cùng nguồn với arXiv ở trên. **API trả 403 từ máy phát triển** → dùng feed dự phòng | `adapters/arxiv.py` (`ArxivQuant`) |
| arXiv q-fin (feed dự phòng) | `https://rss.arxiv.org/atom/q-fin.ST+q-fin.PM+q-fin.TR+q-fin.CP` | Không | Cùng luật arXiv; cập nhật mỗi ngày; ~65 KB, ~31 mục | Cùng điều khoản arXiv | [live] 200 `application/atom+xml` 2026-12-02 | `adapters/arxiv.py` (`_fetch_feed`) |
| GitHub Search (quant) | như GitHub Search ở trên, topic `quantitative-finance`, `algorithmic-trading`, `backtesting`; tạo trong 30 ngày, ≥ 20 sao | `GITHUB_TOKEN` | cùng ngân sách 30 req/phút; thêm 3 request/ngày, cách nhau ≥ 2 giây | Điều khoản GitHub API | [live] 200, mỗi topic 5 repo (2026-12-02) | `adapters/github.py` (`GitHubQuant`) |
| Quantocracy (tổng hợp blog quant) | `https://quantocracy.com/feed/` | Không | ≤ 1 req/ngày. Mỗi mục trỏ về blog gốc | `robots.txt` cho phép (`User-agent: *`, không Disallow). Ta chỉ lấy tiêu đề, link, ngày, mô tả ngắn | [live] 200, 10 mục, mới nhất 2026-12-01 | `adapters/rss.py` (cấu hình) |
| Quantpedia | `https://quantpedia.com/feed/` | Không | ≤ 1 req/ngày | `robots.txt` chỉ chặn `/wp-admin/` và trang tìm kiếm | [live] 200, 10 mục, mới nhất 2026-11-17 | `adapters/rss.py` (cấu hình) |
| QuantInsti Blog | `https://blog.quantinsti.com/rss/` | Không | ≤ 1 req/ngày | `robots.txt` không chặn feed | [live] 200, 15 mục, mới nhất 2026-11-27 | `adapters/rss.py` (cấu hình) |

Quy ước chung: User-Agent `ai-daily/0.1 (+https://github.com/pl1201/ai-daily)`; tôn trọng `robots.txt` với các
endpoint không phải API công khai (RSS); chỉ lấy tiêu đề, link, ngày, mô tả ngắn; không tải toàn văn.

## 2. Dịch vụ hạ tầng và thông báo

| Dịch vụ | Dùng để | Giới hạn / điều kiện hiện hành | Kết luận | Kiểm tra |
| --- | --- | --- | --- | --- |
| GitHub Actions | Cron, crawl, build, deploy | Repo **public**: runner chuẩn miễn phí, không trừ quota. Repo private (gói Free): trừ vào **$12/tháng** compute gộp (≈2.000 phút Linux), hết thì bị chặn nếu không có thẻ | Dùng, **bắt buộc repo public** | [doc] |
| GitHub Pages | Host site | Site ≤ 1 GB; băng thông mềm 100 GB/tháng; deploy timeout 10 phút; giới hạn 10 build/giờ **không áp dụng** khi deploy bằng workflow Actions. **Gói Free chỉ có Pages cho repo public** | Dùng, repo public | [doc] |
| `schedule` của Actions | Chạy mỗi sáng | UTC; chỉ chạy trên default branch; chu kỳ tối thiểu 5 phút; **có thể trễ hoặc bị bỏ khi tải cao, đặc biệt đầu mỗi giờ**; **repo public bị tự tắt cron sau 60 ngày không có hoạt động** | Dùng; cron đặt 3 lượt `7 0`, `37 0`, `17 2` (07:07, 07:37, 09:17 giờ VN) để tránh đầu giờ và chịu được một lượt bị bỏ; lượt sau tự bỏ qua nếu đã có dữ liệu. Thực tế: 3 mốc lịch đầu tiên (2-3/12/2026) không chạy, sau đó chạy trễ 40 phút tới gần 3 giờ; commit dữ liệu mỗi ngày là "hoạt động" nhưng chưa xác minh commit của bot có được tính (xem mục 5) | [doc] |
| GitHub Models | Agent biên tập (spec 8.1) | **Đã ngừng hoàn toàn từ 2026-07-30**: playground, catalog, inference API và BYOK không còn | **BỎ.** Xem [ADR-0002](decisions/ADR-0002-agent-provider.md) | [doc] [live] trang chính thức ghi "GitHub Models has been retired" |
| Ollama | Agent biên tập chạy local (`make crawl`) | Miễn phí, chạy trên máy 8 GB VRAM với model nhỏ (cỡ 3B–8B lượng tử hóa). API: `POST /api/generate` với `model`, `prompt`, `format` (`json` hoặc JSON schema), `stream`, `options`; kết quả ở `response` | Dùng, tùy chọn | [doc] đọc `docs/api.md` chính thức 2026-12-01. **Chưa chạy được trên máy phát triển (chưa cài Ollama)** |
| GitHub Gist API | Đồng bộ tiến độ giữa các thiết bị, gọi từ trình duyệt bằng token của chính bạn (ADR-0008) | `POST /gists` (tạo, `public: false`, `files.<tên>.content`), `PATCH /gists/{id}`, `GET /gists/{id}`; nội dung mỗi file tối đa 1 MB qua API (`truncated: true` nếu vượt). Header gợi ý `X-GitHub-Api-Version: 2026-03-10`. Gist "bí mật" **không riêng tư**: ai có link đọc được, nên nội dung được mã hóa trong trình duyệt trước khi tải lên | Dùng, tùy chọn | [doc] `docs.github.com/en/rest/gists/gists` đọc 2026-12-02. [live] preflight CORS của `api.github.com` cho `POST/PATCH` với `Authorization` và `X-GitHub-Api-Version` trả `Access-Control-Allow-Origin: *`. Trang quyền của token tinh chỉnh liệt kê "Gists" (ghi) nhưng **không có dòng cho đọc**: nếu token tinh chỉnh không đọc được, dùng token classic scope `gist`. **Chưa kiểm chứng với GitHub thật** (test dùng fetch giả) |
| Telegram Bot API | Tin nhắn buổi sáng | Miễn phí ("at no cost"); 1 tin/giây/chat; nhóm ≤ 20 tin/phút; broadcast ≤ ~30 tin/giây; 429 khi vượt. Ta gửi 1 tin/ngày | Dùng, tùy chọn | [doc] giới hạn; [doc] `sendMessage`: `text` bắt buộc 1-4096 ký tự sau khi phân tích thực thể, `parse_mode` tùy chọn, `chat_id` bắt buộc, xem trước link qua `link_preview_options` (đọc văn bản gốc 2026-12-01) |

## 3. Nguồn bị bỏ và lý do

| Nguồn | Lý do | Thay thế |
| --- | --- | --- |
| Anthropic news/engineering | RSS chính thức trả 404 (`/rss.xml`, `/news/rss.xml`, `/engineering/rss.xml`). Feed bên thứ ba trên GitHub (Olshansk/rss-feeds) là kết quả scrape HTML của người khác → vi phạm nguyên tắc "không scrape" và phụ thuộc bên thứ ba | Không có. Nếu Anthropic mở RSS sẽ thêm lại bằng `/add-source` |
| Meta AI blog (`ai.meta.com`) | RSS trả 404 | Meta Engineering (ML) ở bảng trên |
| Microsoft AI blog | `blogs.microsoft.com/ai/feed/` trả 410 (đã gỡ) | Không |
| Hugging Face Papers RSS (`/papers/rss`) | 401 (cần đăng nhập) | API `daily_papers` |
| GitHub Models | Ngừng dịch vụ | Ollama local; xem ADR-0002 |
| Robot Wealth (`robotwealth.com/feed/`) | Feed còn hoạt động nhưng thưa: mục mới nhất 2026-10-13, trước đó 2026-06 (dưới 1 bài/tháng) | Không cần; Quantocracy tổng hợp |
| Hudson & Thames (`hudsonthames.org/feed/`) | Mục mới nhất 2023-10-10: không còn hoạt động | Không |
| QuantStart | Tên miền `www.quantstart.com` không phân giải được (2026-12-02) | Không |
| Alpha Architect (`alphaarchitect.com`) | `robots.txt` trả trang thử thách Cloudflare ("Just a moment...") cho client tự động: nhiều khả năng chặn bot từ IP của Actions | Quantocracy thường dẫn tới bài của họ |
| QuantConnect blog | Feed trả 0 mục (2026-12-02) | Không |
| Bất kỳ trang của WorldQuant BRAIN | Quy tắc dự án (ADR-0006): không kết nối, không scrape, không đọc | Người dùng tự nhập tay |

### Đã cân nhắc và hoãn

| Hạng mục | Lý do hoãn |
| --- | --- |
| Dữ liệu giá thật cho thư viện alpha | Chưa có nguồn miễn phí đã kiểm chứng điều khoản. Dữ liệu giá thường cấm phân phối lại mà repo là public; thư viện alpha hiện chỉ dùng dữ liệu giả. Nếu làm, phải chạy `source-scout` trước |

## 4. Ngân sách request mỗi ngày

| Nguồn | Số request | Ghi chú |
| --- | --- | --- |
| Hacker News | 1–2 | Một truy vấn Algolia là đủ |
| Lobsters | 3 | tag `ai`, `ml`, `devops`, hoặc `python` (chỉnh trong `config/sources.yaml`) |
| dev.to | 4 | một request mỗi tag |
| GitHub Search | 5–6 | một request mỗi topic (llm, machine-learning, mlops, devops, inference); cách nhau ≥ 2 giây, thấp hơn nhiều so với 30/phút |
| arXiv | 1 | Gộp 3 category bằng OR; nếu cần thêm trang thì chờ ≥ 3 giây |
| HF Daily Papers | 1 | |
| arXiv q-fin | 1 | Chờ ≥ 3 giây sau truy vấn cs.\*; nếu API lỗi thì feed dự phòng 1 request |
| GitHub (quant) | 3 | Một request mỗi topic quant |
| RSS | 13 | Mỗi feed một request, có `If-None-Match`/`If-Modified-Since` nếu server hỗ trợ |
| **Tổng** | **~35–40** | Mọi thứ nằm xa dưới các trần ở trên |

## 5. Việc cần xác minh lại khi code

- **Cron bị tắt sau 60 ngày:** tài liệu không định nghĩa "repository activity". Commit dữ liệu hằng ngày do bot tạo
  bằng `GITHUB_TOKEN` có tính hay không chưa được xác nhận. Cách phòng: ghi vào [runbook](runbook.md) (Giai đoạn 6)
  cách bật lại; `/status` hiện "lần chạy gần nhất" để thấy ngay khi cron ngừng; cân nhắc thêm một workflow giữ hoạt động.
- **Commit bằng `GITHUB_TOKEN` không kích hoạt workflow khác:** vì vậy build và deploy phải nằm **trong cùng** `daily.yml`,
  không tách thành workflow chạy theo `push`.
- **HF `daily_papers`:** không có tài liệu chính thức. Adapter phải chịu được việc trường đổi tên hoặc endpoint biến mất
  (nguồn lỗi thì bỏ qua, xem [flows.md](flows.md) luồng 4.5).
- **Algolia HN:** trang tài liệu không trích xuất được, nên giới hạn request chưa có xác nhận chính thức; ta dùng rất ít.
- **Telegram:** đã đối chiếu `sendMessage` với văn bản gốc (xem bảng trên). Chưa gửi thử tin thật vì cần token và chat id của bạn (xem [runbook](runbook.md) mục 6).
- **GitHub "repo mới theo sao" có nhiều repo rác:** lần chạy thật ngày 2026-12-01 có nhiều repo dạng `…-windows` / `…-webui`
  (nghi bơm sao hoặc phát tán mã độc). Đã thêm bộ lọc heuristic (34 → 16 repo), xem [ranking.md](ranking.md) mục 6.
  Có thể loại nhầm/bỏ sót. Site chỉ link ra GitHub, không tải hay chạy gì từ các repo đó.
- **Hacker News không lọc theo chủ đề ở nguồn** (API không hỗ trợ): tin ngoài chủ đề bị hạ điểm bằng từ khóa sở thích,
  xem [ranking.md](ranking.md).
- **Feed trả 0 item không có nghĩa là lỗi:** DeepMind và Meta Engineering đăng thưa; adapter chỉ lấy bài trong 7 ngày gần nhất.
- **API arXiv trả 403 từ GitHub Actions và cả từ máy phát triển (2026-12-02):** một 403 cụt từ CDN, không phụ thuộc User-Agent. Nguyên nhân chưa xác định (chặn theo tần suất hoặc IP). Adapter tự lùi sang feed chính thức ở bảng trên (có test); `verify-sources` coi API bị chặn là cảnh báo chứ không phải lỗi.
- **Dev.to và Lobsters:** chưa tìm thấy quy định về truy cập tự động; nếu bị 429 thì giảm tần suất hoặc bỏ nguồn.
