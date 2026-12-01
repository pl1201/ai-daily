# Xếp hạng, khử trùng lặp và lọc

> Code: [`crawler/pipeline/rank.py`](../crawler/pipeline/rank.py), [`dedupe.py`](../crawler/pipeline/dedupe.py),
> [`crawler/adapters/github.py`](../crawler/adapters/github.py) (bộ lọc repo rác).
> Cấu hình: [`config/interests.yaml`](../config/interests.yaml). Test: [`tests/test_pipeline.py`](../tests/test_pipeline.py).

## Mục lục

1. [Thứ tự xử lý](#1-thứ-tự-xử-lý)
2. [Công thức điểm](#2-công-thức-điểm)
3. [Ví dụ tính tay](#3-ví-dụ-tính-tay)
4. [Khử trùng lặp](#4-khử-trùng-lặp)
5. [Không lặp lại tin hôm trước](#5-không-lặp-lại-tin-hôm-trước)
6. [Lọc repo rác trên GitHub](#6-lọc-repo-rác-trên-github)
7. [Chỉnh theo ý bạn](#7-chỉnh-theo-ý-bạn)
8. [Giới hạn đã biết](#8-giới-hạn-đã-biết)

## 1. Thứ tự xử lý

```mermaid
flowchart LR
  A[Item từ các adapter] --> S[Lọc repo rác\ntrong adapter GitHub]
  S --> D[Khử trùng lặp\nURL, rồi tiêu đề]
  D --> H[Bỏ tin/paper đã hiện hôm trước]
  H --> R[Tính điểm]
  R --> C[Chia theo mục, cắt top 15]
```

## 2. Công thức điểm

```
điểm = (w_src·s_src + w_fresh·s_fresh + w_kw·s_kw) × (offtopic_penalty nếu không khớp từ khóa nào)
```

Mặc định: `w_src = 0.45`, `w_fresh = 0.25`, `w_kw = 0.30`, `offtopic_penalty = 0.6`. Mọi điểm thành phần nằm trong 0–100; điểm cuối bị chặn trong 0–100.

| Thành phần | Định nghĩa | Vì sao |
| --- | --- | --- |
| `s_src` | `100 · ln(1+p) / ln(1+p_max)` với `p` là chỉ số chính của item và `p_max` là lớn nhất **trong cùng nguồn**. Chỉ số chính theo thứ tự: `points` (HN), `stars` (GitHub), `upvotes` (HF), `reactions` (dev.to). Nguồn không có chỉ số (RSS blog, arXiv, Lobsters) lấy **50** (trung tính). Cộng 10 cho mỗi nguồn khác cũng đăng item này (tối đa 100) | Log để một bài 5.000 điểm không lấn át hoàn toàn bài 500 điểm; chuẩn hóa theo nguồn để điểm HN và sao GitHub so được với nhau |
| `s_fresh` | `100 · 0.5^(tuổi_giờ / half_life)`; half_life: tin dev 12 giờ, tin AI 36 giờ, paper 48 giờ, repo 72 giờ | Tin dev nguội nhanh; repo và paper sống lâu hơn |
| `s_kw` | `min(100, 100 · W / keyword_cap)` với `keyword_cap = 3`. `W` là tổng trọng số các từ khóa khớp (mỗi từ một lần): khớp ở **tiêu đề** tính đủ, khớp ở **tag/tóm tắt** tính nửa. Trọng số 1–3 trong `interests.yaml` | Một từ khóa mạnh (3) ở tiêu đề là đủ điểm tối đa |
| penalty | Nếu `W = 0` thì nhân điểm với 0.6 | Tin ngoài chủ đề (ví dụ đồ điện tử trên HN) không chiếm chỗ dù nhiều điểm |

Khớp từ khóa không phân biệt hoa thường và theo ranh giới từ: `ai` không khớp trong `paragraphs`, còn `llama.cpp` khớp được.

Điểm bằng nhau thì xếp theo ngày đăng mới hơn, rồi theo tiêu đề (để thứ tự ổn định giữa các lần chạy).

## 3. Ví dụ tính tay

Bài HN: tiêu đề "Speculative decoding speeds up inference", 100 điểm, đăng 6 giờ trước; bài HN điểm cao nhất hôm nay có 1.000 điểm.

```
s_src   = 100 · ln(101) / ln(1001) = 100 · 4.6151 / 6.9088 = 66.80
s_fresh = 100 · 0.5^(6/12)        = 70.71
s_kw    : 'speculative decoding' (3) + 'inference' (3) = 6 ≥ cap 3  →  100
điểm    = 0.45·66.80 + 0.25·70.71 + 0.30·100
        = 30.06 + 17.68 + 30.00 = 77.74  →  77.7
```

Cùng bài đó nhưng tiêu đề không khớp từ khóa nào (`s_kw = 0`) và cùng độ mới: `(0.45·66.80 + 0.25·70.71) · 0.6 = 47.74 · 0.6 = 28.6`.
Test `test_rank_hand_computed_example` kiểm tra đúng con số 77.7.

## 4. Khử trùng lặp

Hai item bị coi là trùng khi:

1. **URL đã chuẩn hóa giống nhau**: bỏ `utm_*`, `fbclid`…, fragment, `www.`, dấu `/` cuối, hạ chữ thường host. URL arXiv bỏ hậu tố phiên bản (`v2`).
2. **Hoặc cùng mục và tiêu đề gần giống**: tách từ, bỏ tiền tố "Show HN:/Ask HN:", độ tương đồng Jaccard ≥ 0.85, và cả hai tiêu đề có ≥ 4 từ (tiêu đề ngắn không đủ căn cứ).

Khi trùng, giữ item của nguồn giàu dữ liệu hơn (GitHub và HF Daily Papers hơn arXiv hơn các nguồn còn lại), ghi nguồn kia vào `also_on`,
giữ số liệu của nó dưới dạng `<nguồn>_<tên>` (ví dụ `hackernews_points`) và bổ sung tag. Ví dụ: bài HN trỏ tới repo GitHub thành một thẻ repo kèm "cũng trên Hacker News".

## 5. Không lặp lại tin hôm trước

Tin dev, tin AI và paper đã có trong file ngày gần nhất trước đó thì bị loại, để mục "Tin AI" (cửa sổ 7 ngày vì blog ít bài) không hiện lại cùng một bài mỗi sáng.
**Repo thì vẫn hiện lại** vì ta cần so số sao giữa các ngày để tìm "sao tăng nhanh".

## 6. Lọc repo rác trên GitHub

Truy vấn "repo tạo trong 7 ngày, sắp theo sao" thu hút repo bơm sao hoặc phát tán bản "crack". Lần chạy thật ngày 2026-12-01: 34 repo, sau lọc còn 16.
Mỗi dấu hiệu cộng 1 điểm nghi ngờ; từ `spam_threshold` (mặc định 2) điểm thì loại:

| Dấu hiệu | Điều kiện |
| --- | --- |
| Ít mã nhưng nhiều sao | ≥ 100 sao, `size` ≤ 30 KB, 0 issue mở |
| Ít fork | ≥ 100 sao và `forks/sao < 0.05` |
| Mô tả lặp từ | ≥ 6 từ và tỉ lệ từ khác nhau < 50% |
| Từ khóa "bản crack" | ≥ 100 sao và tên/mô tả có `windows`, `download`, `crack`, `activator`, `keygen`, `serial`, `free`, `installer`, `setup` |

Không dấu hiệu nào đủ để loại một mình, vì từng dấu hiệu riêng lẻ vẫn gặp ở repo thật (ví dụ danh sách tài nguyên nhỏ).
Repo bị loại được ghi ở mức log `INFO` kèm lý do. Đây là heuristic, **có thể loại nhầm hoặc bỏ sót**; chỉnh `spam_threshold` trong `config/sources.yaml`.
Site chỉ link ra GitHub, không tải hay chạy gì từ các repo.

## 7. Chỉnh theo ý bạn

- Thêm/bớt từ khóa hoặc đổi trọng số: sửa `keywords` trong `config/interests.yaml`.
- Muốn ưu tiên độ mới hơn: tăng `weight_freshness`, giảm `weight_source` (tổng nên bằng 1).
- Muốn nhẹ tay với tin ngoài chủ đề: tăng `offtopic_penalty` về gần 1.
- Chạy lại `make test` sau khi đổi; test ví dụ tính tay sẽ đỏ nếu bạn đổi trọng số mặc định (cập nhật con số trong test và tài liệu này).

## 8. Giới hạn đã biết

- Điểm `s_src` chuẩn hóa theo nguồn nên "bài tốt nhất của một nguồn nhỏ" cũng được 100; độ chênh giữa các nguồn đến từ độ mới và từ khóa.
- Khớp từ khóa theo chuỗi, không hiểu ngữ nghĩa: "agent" có thể khớp "real estate agent". Chấp nhận ở mức cá nhân.
- Lobsters và arXiv không có chỉ số phổ biến trong dữ liệu ta lấy, nên xếp hạng chủ yếu nhờ từ khóa và độ mới.
