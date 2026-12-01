---
title: "LLM-as-a-judge: dùng được, nhưng phải kiểm soát thiên vị"
track: evaluation-stats
order: 4
level: intermediate
prerequisites: [evaluation-stats/eval-set-design-and-contamination]
est_minutes: 9
tags: [llm-as-judge, evaluation, bias, position-bias, agreement, kappa]
sources:
  - title: "FastChat: llm_judge (MT-Bench)"
    url: "https://github.com/lm-sys/FastChat/tree/main/fastchat/llm_judge"
    kind: official
    note: "Mã và prompt chấm của MT-Bench; đọc prompt để hiểu cách hỏi giám khảo."
  - title: "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena"
    url: "https://arxiv.org/abs/2306.05685"
    kind: paper
    published: 2023-06-09
  - title: "Large Language Models are not Fair Evaluators"
    url: "https://arxiv.org/abs/2305.17926"
    kind: paper
    published: 2023-05-29
quiz:
  - q: "Thiên vị vị trí (position bias) của LLM-judge là gì và cách giảm đơn giản nhất?"
    options:
      - "Giám khảo thích câu trả lời dài; giảm bằng cách cắt ngắn"
      - "Kết quả đổi theo thứ tự hai đáp án xuất hiện; giảm bằng cách chấm hai lần với thứ tự đảo và chỉ tính khi nhất quán"
      - "Giám khảo thiên vị mô hình cùng hãng; giảm bằng cách dùng nhiều hãng"
      - "Giám khảo chấm kém câu tiếng Việt"
    answer: 1
    explain: "Paper 'not Fair Evaluators' cho thấy xếp hạng có thể bị thao túng chỉ bằng đổi thứ tự xuất hiện. Cân bằng vị trí (chấm cả hai thứ tự rồi tổng hợp) là biện pháp cơ bản."
  - q: "Giám khảo đồng ý với người 81% số cặp, nhưng hai bên đều chọn 'A' phần lớn. Vì sao nên báo thêm Cohen's kappa?"
    options:
      - "Kappa luôn cao hơn đồng thuận thô"
      - "Kappa trừ đi phần đồng thuận có thể xảy ra ngẫu nhiên do phân bố nhãn lệch"
      - "Kappa đo độ dài câu trả lời"
      - "Kappa chỉ dùng cho hồi quy"
    answer: 1
    explain: "Khi nhãn lệch, hai bên đồng ý nhiều ngay cả ngẫu nhiên. Kappa = (po − pe)/(1 − pe) hiệu chỉnh phần này; trong ví dụ của bài đồng thuận thô 0,81 nhưng kappa 0,61."
  - q: "Trước khi dùng LLM-judge thay người chấm cho một tác vụ mới, việc nên làm đầu tiên là gì?"
    options:
      - "Dùng luôn vì paper nói đồng thuận trên 80%"
      - "Gán nhãn một tập nhỏ bằng người, đo mức đồng thuận (kappa) của giám khảo với người trên chính tác vụ của bạn"
      - "Tăng nhiệt độ của giám khảo"
      - "Dùng mô hình đang được đánh giá làm giám khảo"
    answer: 1
    explain: "Mức đồng thuận trong paper là trên MT-bench và Chatbot Arena, không đảm bảo cho tác vụ và ngôn ngữ của bạn. Hiệu chuẩn với một tập nhãn người trước khi tin."
status: draft
last_verified: null
---

## Vì sao cần biết

Chấm câu trả lời mở (tóm tắt, hội thoại, giải thích) bằng người thì chậm và đắt; chấm bằng quy tắc thì không bắt được chất lượng. Dùng một LLM mạnh làm **giám khảo** rẻ và nhanh, nên rất phổ biến. Nhưng giám khảo có thiên vị riêng; dùng không kiểm soát thì điểm số phản ánh thói quen của giám khảo hơn là chất lượng thật. Bài này cho bạn danh sách thiên vị đã được ghi nhận và cách đo, giảm chúng.

## Trực giác

Một giám khảo là một người chấm bài rất nhanh nhưng có "gu": thích bài dài, thích bài xuất hiện trước, thích văn mình viết. Muốn dùng, ta không cố tìm giám khảo hoàn hảo mà **đo gu của họ so với người** và **thiết kế phép chấm sao cho gu đó triệt tiêu** (đảo thứ tự, nhiều phiếu).

## Cơ chế chi tiết

**Thiên vị đã ghi nhận.** Paper MT-Bench nêu thiên vị vị trí, độ dài (verbosity), tự ưu ái (self-enhancement) và khả năng suy luận hạn chế của giám khảo, và đề xuất vài cách giảm; họ báo cáo giám khảo mạnh như GPT-4 đạt trên 80% đồng thuận với sở thích của người, bằng mức đồng thuận giữa người với người. Paper "not Fair Evaluators" cho thấy xếp hạng có thể bị thao túng chỉ bằng đổi thứ tự xuất hiện của đáp án: ví dụ Vicuna-13B thắng ChatGPT ở 66 trên 80 câu khi ChatGPT làm giám khảo. Họ đề xuất hiệu chuẩn bằng nhiều bằng chứng, cân bằng vị trí và phản hồi từ con người.

**Các cách giảm thiên vị**
- **Cân bằng vị trí**: chấm mỗi cặp hai lần với thứ tự đảo; chỉ tính thắng khi hai lần nhất quán, còn lại tính hòa.
- **Rubric rõ ràng** và yêu cầu giám khảo nêu lý do trước điểm.
- **Tham chiếu**: cho giám khảo đáp án chuẩn khi có (đặc biệt toán, mã).
- **Không dùng chính mô hình được đánh giá làm giám khảo**; ưu tiên giám khảo khác họ.
- **Chấm điểm đơn lẻ** có thể ít nhạy thứ tự hơn nhưng kém ổn định về thang điểm; so cặp thường ổn định hơn.

**Hiệu chuẩn với người.** Gán nhãn một tập nhỏ bằng người, tính đồng thuận thô và **Cohen's kappa** `κ = (p_o − p_e)/(1 − p_e)` để trừ đồng thuận ngẫu nhiên.

```mermaid
flowchart LR
  P[Cặp đáp án A, B] --> J1[Giám khảo: A trước B]
  P --> J2[Giám khảo: B trước A]
  J1 --> C{Nhất quán?}
  J2 --> C
  C -->|có| W[Ghi thắng/thua]
  C -->|không| T[Ghi hòa / loại]
  W --> K[So với nhãn người:\nđồng thuận, kappa]
  T --> K
```

## Ví dụ chạy được

Tính đồng thuận, Cohen's kappa và độ nhất quán sau đảo thứ tự (cần numpy). Dữ liệu là 16 cặp nhãn tự đặt để minh họa phép tính, không phải đo trên giám khảo thật:

```python
import numpy as np

human = list("AABBABAABBABABAA")                 # nhãn của người
judge = list("AABAABABBBAAABAA")                 # nhãn của LLM-judge cho cùng 16 cặp

def cohen_kappa(x, y):
    x, y = np.array(x), np.array(y)
    po = (x == y).mean()                                              # đồng thuận quan sát
    pe = sum((x == c).mean() * (y == c).mean() for c in set(x) | set(y))   # đồng thuận ngẫu nhiên
    return (po - pe) / (1 - pe)

print(f"đồng thuận thô = {np.mean(np.array(human) == np.array(judge)):.3f}")
print(f"Cohen kappa    = {cohen_kappa(human, judge):.3f}")

# Kiểm tra thiên vị vị trí: cùng 10 cặp, hỏi hai lần với thứ tự đảo; quy nhãn về cùng tên mô hình
lan_1 = list("XXXYXXXYXX")                       # đáp án nào thắng khi X đứng trước
lan_2 = list("YXYYYXYYYX")                       # đáp án nào thắng khi Y đứng trước
consistent = np.mean([p == q for p, q in zip(lan_1, lan_2)])
print(f"nhất quán sau khi đảo thứ tự = {consistent:.0%}")
```

Kết quả khi chạy (2026-12-01):

```
đồng thuận thô = 0.812
Cohen kappa    = 0.613
nhất quán sau khi đảo thứ tự = 50%
```

Đồng thuận thô 81% nghe tốt, nhưng kappa 0,61 mới là "khá". Còn nhất quán 50% sau khi đảo thứ tự nghĩa là một nửa số phán quyết phụ thuộc vị trí: dùng giám khảo đó mà không đảo thứ tự là đo thiên vị, không phải chất lượng.

## Trong production

- **Hiệu chuẩn trước**: 50-200 cặp có nhãn người, đo kappa; làm lại khi đổi giám khảo, prompt hoặc ngôn ngữ.
- **Ghi lại mọi thứ**: phiên bản giám khảo, prompt chấm, nhiệt độ (đặt thấp hoặc 0), vì giám khảo cũng "trôi" khi nhà cung cấp cập nhật mô hình.
- **Chi phí**: chấm hai thứ tự gấp đôi lượt gọi; cân đối bằng việc dùng giám khảo nhỏ hơn cho sàng lọc, giám khảo mạnh cho ca sát nút.
- **Dùng người ở rìa**: ca giám khảo không chắc hoặc không nhất quán chuyển cho người.
- **Đánh giá tiếng Việt**: kiểm tra riêng; kết quả đồng thuận ở tiếng Anh không chuyển sang miễn phí.

## Lỗi hay gặp

1. **Dùng một giám khảo, một thứ tự** và tin điểm tuyệt đối.
2. **Giám khảo cùng hãng với mô hình được chấm** (tự ưu ái).
3. **Thưởng độ dài vô tình**: prompt không cấm thì câu dài thắng; kiểm tra tương quan giữa độ dài và điểm.
4. **Chỉ báo đồng thuận thô** khi nhãn lệch.
5. **Không giữ nhãn người để theo dõi trôi** của giám khảo.

## Câu hỏi phỏng vấn thường gặp

1. **Những thiên vị nào của LLM-judge và cách giảm?** Gợi ý: vị trí, độ dài, tự ưu ái; đảo thứ tự, rubric, tham chiếu, giám khảo khác họ, hiệu chuẩn với người.
2. **Đo chất lượng của giám khảo thế nào?** Gợi ý: so với nhãn người bằng đồng thuận và kappa; kiểm nhất quán khi đảo thứ tự; theo dõi theo thời gian.
3. **Khi nào không nên dùng LLM-judge?** Gợi ý: có đáp án kiểm chứng tự động (mã chạy, đáp án số); tác vụ cần chuyên môn mà giám khảo kém; quyết định rủi ro cao không có người rà soát.
