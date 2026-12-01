---
title: "Xếp hạng bằng so sánh cặp: Bradley-Terry và độ bất định của bảng xếp hạng"
track: evaluation-stats
order: 5
level: advanced
prerequisites: [evaluation-stats/confidence-intervals-for-evals]
est_minutes: 10
tags: [bradley-terry, leaderboard, pairwise, ranking, chatbot-arena, uncertainty]
sources:
  - title: "LMArena (Chatbot Arena)"
    url: "https://lmarena.ai/"
    kind: official
    note: "Nền tảng công khai thu phiếu so sánh cặp từ người dùng."
  - title: "statsmodels: Logit (hồi quy logistic)"
    url: "https://www.statsmodels.org/stable/generated/statsmodels.discrete.discrete_model.Logit.html"
    kind: official
    note: "Bradley-Terry có thể viết dưới dạng hồi quy logistic trên hiệu của các chỉ báo mô hình."
  - title: "A Unified Perturbation Framework for Analyzing Leaderboard Stability and Manipulation"
    url: "https://arxiv.org/abs/2605.15761"
    kind: paper
    published: 2026-05-15
    note: "Preprint, chưa bình duyệt. Theo abstract: các thay đổi dưới 1% số ván có thể đổi mô hình đứng đầu."
  - title: "Prompt-Dependent Ranking of Large Language Models with Uncertainty Quantification"
    url: "https://arxiv.org/abs/2603.03336"
    kind: paper
    published: 2026-02-11
    note: "Preprint, chưa bình duyệt. Theo abstract: các bảng xếp hạng thường dùng ước lượng điểm mà bỏ qua nhiễu ước lượng."
  - title: "Chatbot Arena: An Open Platform for Evaluating LLMs by Human Preference"
    url: "https://arxiv.org/abs/2403.04132"
    kind: paper
    published: 2024-03-07
quiz:
  - q: "Trong mô hình Bradley-Terry, xác suất mô hình i thắng mô hình j phụ thuộc vào điều gì?"
    options:
      - "Số ván đã chơi"
      - "Hiệu điểm sức mạnh: P(i thắng j) = 1 / (1 + exp(−(s_i − s_j)))"
      - "Thứ tự ra mắt"
      - "Tổng số phiếu của i"
    answer: 1
    explain: "Bradley-Terry gán mỗi mô hình một điểm sức mạnh; xác suất thắng là hàm logistic của hiệu điểm. Ước lượng điểm bằng cực đại hóa hợp lý (tương đương hồi quy logistic)."
  - q: "Vì sao bảng xếp hạng nên kèm khoảng tin cậy hoặc khoảng hạng?"
    options:
      - "Để trông chuyên nghiệp hơn"
      - "Vì điểm được ước lượng từ số ván hữu hạn; hai mô hình gần nhau có thể đổi chỗ chỉ do nhiễu lấy mẫu"
      - "Vì Bradley-Terry không ra điểm"
      - "Vì khoảng tin cậy làm điểm cao hơn"
    answer: 1
    explain: "Trong mô phỏng của bài với 300 ván, hai mô hình ở giữa có khoảng hạng 2-3 chồng nhau: không thể nói ai hơn ai. Báo thứ hạng như số chắc chắn là sai."
  - q: "Cách bootstrap nào hợp lý để lấy khoảng hạng trong Bradley-Terry?"
    options:
      - "Lấy mẫu lại các mô hình"
      - "Lấy mẫu lại có hoàn lại các ván đấu, ước lượng lại điểm, ghi hạng, lặp nhiều lần"
      - "Đổi seed của mô hình"
      - "Chỉ chạy lại một lần"
    answer: 1
    explain: "Đơn vị dữ liệu độc lập là ván đấu. Lấy mẫu lại ván rồi fit lại cho phân phối của hạng, từ đó lấy khoảng phân vị."
status: draft
last_verified: null
---

## Vì sao cần biết

Với tác vụ mở, người ta thường không chấm điểm tuyệt đối mà **so cặp**: "câu trả lời nào tốt hơn?". Từ hàng nghìn ván so cặp, ta dựng bảng xếp hạng (Chatbot Arena là ví dụ nổi tiếng). Mô hình thống kê phía sau (Bradley-Terry) và cách đọc đúng độ bất định của bảng xếp hạng là kiến thức cần thiết cả khi bạn đọc leaderboard công khai lẫn khi tự xây bảng xếp hạng nội bộ bằng LLM-judge.

## Trực giác

Giải đấu cờ vua: không cần mọi cặp đấu với nhau, chỉ cần đủ ván là suy ra được "sức" từng người. Ai thắng nhiều người mạnh được điểm cao hơn ai thắng nhiều người yếu. Bradley-Terry chính là phiên bản xác suất của ý tưởng đó, và Elo là cách cập nhật dần tương tự.

## Cơ chế chi tiết

**Mô hình.** Mỗi mô hình `k` có điểm `s_k`. Xác suất `i` thắng `j`:

```
P(i thắng j) = 1 / (1 + exp(−(s_i − s_j)))
```

Chỉ hiệu điểm có nghĩa, nên chuẩn hóa (ví dụ trung bình bằng 0). Ước lượng bằng cực đại hóa hợp lý trên các ván: cách tương đương là hồi quy logistic với đặc trưng là hiệu chỉ báo hai mô hình. Cách lặp kiểu MM (Zermelo): `s_k ← (số thắng của k) / Σ_{ván có k} 1/(s_k + s_đối thủ)` rồi chuẩn hóa.

**Paper Chatbot Arena** mô tả nền tảng thu phiếu so cặp từ cộng đồng (đã có hơn 240 nghìn phiếu tại thời điểm viết paper), phương pháp thống kê dùng để xếp hạng, và xác nhận phiếu cộng đồng đồng thuận tốt với chuyên gia.

**Độ bất định.** Điểm được ước từ số ván hữu hạn nên có sai số, đặc biệt các mô hình gần nhau. Hai preprint trong Đọc thêm bàn đúng điểm này: một công bố rằng các thay đổi nhắm mục tiêu dưới 1% ván có thể làm đổi mô hình đứng đầu và giảm tương quan hạng (theo abstract), một đề xuất xếp hạng kèm lượng hóa bất định thay vì chỉ ước điểm.

**Khoảng hạng bằng bootstrap**: lấy mẫu lại các ván có hoàn lại, fit lại, ghi hạng, lặp nhiều lần, lấy phân vị.

```mermaid
flowchart LR
  G[Các ván đấu\nthắng - thua] --> F[Fit Bradley-Terry\nđiểm s_k]
  F --> L[Bảng điểm]
  G --> BS[Bootstrap theo ván\nlặp 300-1000 lần]
  BS --> F2[Fit lại mỗi lần]
  F2 --> R[Phân phối hạng\nkhoảng 95%]
  R --> LB[Bảng xếp hạng\nkèm khoảng hạng]
  L --> LB
```

## Ví dụ chạy được

Mô phỏng 300 ván giữa 4 mô hình có sức mạnh thật `[1.0, 0.7, 0.6, 0.0]`, fit Bradley-Terry bằng thuật toán MM và bootstrap để lấy khoảng hạng (cần numpy):

```python
import numpy as np

rng = np.random.default_rng(0)
K, M = 4, 300
true_skill = np.array([1.0, 0.7, 0.6, 0.0])      # "sức mạnh" thật của 4 mô hình

i = rng.integers(0, K, M)
j = (i + rng.integers(1, K, M)) % K              # đối thủ khác i
i_wins = rng.random(M) < 1 / (1 + np.exp(-(true_skill[i] - true_skill[j])))
win, lose = np.where(i_wins, i, j), np.where(i_wins, j, i)

def fit_bradley_terry(win, lose, iters=200):
    s = np.ones(K)
    for _ in range(iters):                       # thuật toán MM (Zermelo)
        new = np.empty(K)
        for k in range(K):
            games = (win == k) | (lose == k)
            opp = np.where(win[games] == k, lose[games], win[games])
            new[k] = (win == k).sum() / (1 / (s[k] + s[opp])).sum()
        s = new / new.mean()
    return np.log(s)

score = fit_bradley_terry(win, lose)
print("điểm BT (chuẩn hóa):", np.round(score - score.mean(), 2))

ranks = []
for _ in range(300):                             # bootstrap theo ván đấu
    idx = rng.integers(0, M, M)
    sc = fit_bradley_terry(win[idx], lose[idx])
    ranks.append((-sc).argsort().argsort() + 1)
ranks = np.array(ranks)
for k in range(K):
    lo, hi = np.percentile(ranks[:, k], [2.5, 97.5])
    print(f"mô hình {k}: hạng {int(lo)} đến {int(hi)} (khoảng 95%)")
```

Kết quả khi chạy (2026-12-01):

```
điểm BT (chuẩn hóa): [ 0.69  0.01  0.15 -0.84]
mô hình 0: hạng 1 đến 1 (khoảng 95%)
mô hình 1: hạng 2 đến 3 (khoảng 95%)
mô hình 2: hạng 2 đến 3 (khoảng 95%)
mô hình 3: hạng 4 đến 4 (khoảng 95%)
```

Với 300 ván, mô hình mạnh nhất và yếu nhất tách rõ, nhưng hai mô hình giữa (sức thật 0,7 và 0,6) có khoảng hạng chồng nhau: bảng xếp hạng ở đây thậm chí đặt mô hình 2 cao hơn mô hình 1 (0,15 so với 0,01) trái với sức thật. Đây là minh họa trên dữ liệu tổng hợp.

## Trong production

- **Bảng xếp hạng nội bộ**: dùng LLM-judge so cặp (đảo thứ tự, xem bài trước), fit Bradley-Terry, báo khoảng hạng. Ít mô hình, ít ván thì khoảng rộng; đừng cắt khoảng đi.
- **Lên lịch ván đấu thông minh**: dồn thêm ván cho các cặp gần nhau, nơi bất định lớn, thay vì cặp đã rõ.
- **Cẩn thận phân phối câu hỏi**: bảng xếp hạng chỉ đúng với phân phối prompt đã dùng; phân phối khác (ví dụ tiếng Việt, mã) có thể cho xếp hạng khác.
- **Kiểm tra khả năng bị thao túng**: nếu ai đó có thể tạo phiếu hàng loạt, bảng xếp hạng nhạy với các thay đổi nhỏ (xem preprint).
- **Hòa**: xử lý rõ ràng (tính nửa thắng hoặc mô hình có hòa); đừng bỏ lặng lẽ.

## Lỗi hay gặp

1. **Đọc thứ hạng như số chắc chắn** khi khoảng hạng chồng nhau.
2. **Dùng Elo cập nhật tuần tự** trên dữ liệu không theo thứ tự thời gian thật; Bradley-Terry cực đại hóa hợp lý ổn định hơn cho tập tĩnh.
3. **Bỏ qua thiên vị của người/giám khảo** (độ dài, vị trí) trong chính phiếu.
4. **So điểm giữa hai bảng xếp hạng khác nhau** (thang chuẩn hóa khác).
5. **Quá ít ván cho mỗi cặp**, nên ma trận đối đầu thưa và ước lượng không ổn định.

## Câu hỏi phỏng vấn thường gặp

1. **Bradley-Terry là gì và khác Elo thế nào?** Gợi ý: mô hình xác suất thắng theo hiệu điểm; ước lượng cực đại hóa hợp lý trên toàn bộ dữ liệu; Elo là cập nhật trực tuyến xấp xỉ.
2. **Làm sao biết hai mô hình trên bảng xếp hạng có thật sự khác nhau?** Gợi ý: khoảng tin cậy của hiệu điểm hoặc khoảng hạng bằng bootstrap theo ván.
3. **Rủi ro của bảng xếp hạng dựa trên phiếu cộng đồng?** Gợi ý: lệch phân phối prompt/người dùng, thiên vị độ dài, có thể bị thao túng, bất định lớn với mô hình mới ít ván.
