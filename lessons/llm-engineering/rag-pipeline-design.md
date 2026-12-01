---
title: "Thiết kế pipeline RAG: từ chia đoạn đến đóng gói ngữ cảnh"
track: llm-engineering
order: 1
level: intermediate
prerequisites: []
est_minutes: 10
tags: [rag, retrieval, chunking, context, llm, bm25]
sources:
  - title: "LangChain: Build a RAG app (tutorial)"
    url: "https://python.langchain.com/docs/tutorials/rag/"
    kind: official
    note: "Ví dụ đầu-cuối; chú ý các bước index, retrieve, generate."
  - title: "When Is Additional Retrieval Worthwhile? A Cost-Aware Study of Evidence Gain and Answer Reliability in RAG"
    url: "https://arxiv.org/abs/2610.37358"
    kind: paper
    published: 2026-10-27
    note: "Preprint mới, chưa bình duyệt. Theo abstract: truy xuất thêm có thể không cần cho nhiều câu hỏi, và tăng bằng chứng không luôn thành câu trả lời đúng."
  - title: "Lost in the Middle: How Language Models Use Long Contexts"
    url: "https://arxiv.org/abs/2307.03172"
    kind: paper
    published: 2023-07-06
  - title: "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks"
    url: "https://arxiv.org/abs/2005.11401"
    kind: paper
    published: 2020-05-22
quiz:
  - q: "Ngoài việc cung cấp kiến thức mới, RAG còn giải quyết hai vấn đề nào mà paper gốc nêu ra?"
    options:
      - "Tốc độ huấn luyện và kích thước batch"
      - "Cung cấp nguồn gốc (provenance) cho câu trả lời và cập nhật kiến thức mà không huấn luyện lại"
      - "Giảm số tham số mô hình và nén KV cache"
      - "Dịch ngôn ngữ và tóm tắt"
    answer: 1
    explain: "Abstract của paper RAG nêu việc cung cấp provenance và cập nhật kiến thức thế giới là các vấn đề mở của mô hình chỉ dùng bộ nhớ tham số; truy xuất từ bộ nhớ ngoài giúp cả hai."
  - q: "Theo 'Lost in the Middle', vị trí nào của thông tin liên quan trong ngữ cảnh cho hiệu quả cao nhất?"
    options:
      - "Ở giữa ngữ cảnh"
      - "Ở đầu hoặc cuối ngữ cảnh"
      - "Vị trí không ảnh hưởng"
      - "Luôn ở cuối"
    answer: 1
    explain: "Paper thấy hiệu quả thường cao nhất khi thông tin liên quan ở đầu hoặc cuối đầu vào và giảm đáng kể khi nằm giữa, kể cả với mô hình ngữ cảnh dài. Vì vậy thứ tự các đoạn truy xuất được quan trọng."
  - q: "Hệ RAG trả lời sai dù đoạn chứa đáp án có trong kho dữ liệu. Nên kiểm tra theo thứ tự nào?"
    options:
      - "Đổi sang mô hình lớn hơn ngay"
      - "Đoạn đúng có được truy xuất không (recall@k), rồi có vào ngữ cảnh cuối không, rồi mô hình dùng đúng không"
      - "Tăng nhiệt độ"
      - "Giảm kích thước đoạn xuống một câu"
    answer: 1
    explain: "Tách lỗi theo tầng: truy xuất, đóng gói ngữ cảnh, sinh. Đo recall@k trước vì nếu đoạn đúng không được lấy ra thì đổi mô hình không giúp."
status: draft
last_verified: null
---

## Vì sao cần biết

[RAG](/glossary/rag) (retrieval-augmented generation) là mẫu thiết kế phổ biến nhất để đưa kiến thức riêng, mới và có thể trích nguồn vào LLM mà không huấn luyện lại. Nhưng "thêm vector database" không tự cho ra hệ tốt: chất lượng quyết định bởi cách chia đoạn, truy xuất, xếp ngữ cảnh và đánh giá từng tầng. Biết khung này giúp bạn gỡ lỗi có hệ thống thay vì thử bừa.

## Trực giác

RAG giống thi mở sách: mô hình là thí sinh, kho tài liệu là sách, bộ truy xuất là người lật sách hộ. Nếu người lật sách đưa nhầm trang, thí sinh giỏi mấy cũng sai; nếu đưa đủ trang nhưng chèn đáp án vào giữa một chồng dày, thí sinh có thể bỏ sót. Vì vậy cần cả **lật đúng trang** (truy xuất) lẫn **đặt trang đúng chỗ** (đóng gói ngữ cảnh).

## Cơ chế chi tiết

Paper RAG gốc kết hợp bộ nhớ tham số (mô hình) với bộ nhớ phi tham số (kho truy xuất) cho sinh văn bản; lý do nêu ra gồm cung cấp provenance và cập nhật kiến thức.

```mermaid
flowchart LR
  subgraph Index[Offline: lập chỉ mục]
    D[Tài liệu] --> C[Làm sạch\nchia đoạn]
    C --> E[Mã hóa\nBM25 / embedding]
    E --> S[(Kho chỉ mục)]
  end
  subgraph Query[Online: mỗi câu hỏi]
    Q[Câu hỏi] --> R[Truy xuất top-k]
    S --> R
    R --> P[Xếp hạng lại,\nđóng gói ngữ cảnh]
    P --> G[LLM sinh,\ntrích nguồn]
  end
```

**1. Chia đoạn (chunking).** Đoạn quá dài pha loãng tín hiệu và tốn ngữ cảnh; đoạn quá ngắn mất ngữ cảnh. Cắt theo cấu trúc (tiêu đề, đoạn văn) trước, theo kích thước sau; giữ metadata (tài liệu, mục, ngày) để lọc và trích nguồn; cân nhắc chồng lấn nhỏ giữa các đoạn.

**2. Truy xuất.** Từ vựng ([BM25](/glossary/bm25)), vector ([embedding](/glossary/embedding)) hoặc kết hợp (bài sau). Đo **recall@k**: đoạn đúng có nằm trong top-k không.

**3. Đóng gói ngữ cảnh.** Chọn các đoạn vừa ngân sách token. Theo "Lost in the Middle", hiệu quả thường cao nhất khi thông tin liên quan ở đầu hoặc cuối và giảm khi ở giữa; nên đặt đoạn tốt nhất ở các rìa, kể cả với mô hình ngữ cảnh dài.

**4. Sinh.** Chỉ dẫn mô hình trả lời dựa trên ngữ cảnh, trích nguồn, và nói "không biết" khi ngữ cảnh không đủ.

**5. Biết khi nào không truy xuất thêm.** Preprint trong Đọc thêm xét chính sách truy xuất theo chi phí: thêm truy xuất có thể không cần thiết cho nhiều câu hỏi, và tăng bằng chứng truy xuất không luôn chuyển thành câu trả lời đúng hơn.

## Ví dụ chạy được

Thuần Python (CPU): BM25 tự cài trên 8 đoạn tiếng Việt, đo recall rồi đóng gói ngữ cảnh với tốt nhất ở đầu, tốt nhì ở cuối:

```python
import math, re
from collections import Counter

DOCS = [
    "Hà Nội là thủ đô của Việt Nam, nằm bên bờ sông Hồng.",
    "Phở là món ăn truyền thống của Hà Nội, nước dùng ninh từ xương bò.",
    "Sông Mê Kông chảy qua nhiều quốc gia và đổ ra biển ở đồng bằng sông Cửu Long.",
    "Tiền gửi tiết kiệm có kỳ hạn thường có lãi suất cao hơn không kỳ hạn.",
    "Lãi suất cho vay phụ thuộc chính sách tiền tệ của ngân hàng trung ương.",
    "Docker đóng gói ứng dụng cùng thư viện phụ thuộc vào một image có thể chạy ở mọi nơi.",
    "Kubernetes lập lịch container lên các node dựa trên yêu cầu tài nguyên.",
    "Quantization giảm số bit biểu diễn trọng số để mô hình chiếm ít bộ nhớ hơn.",
]
QUERIES = {
    "thủ đô của Việt Nam là gì": 0,
    "món ăn truyền thống Hà Nội": 1,
    "lãi suất tiền gửi có kỳ hạn": 3,
    "kubernetes lập lịch container": 6,
    "giảm bộ nhớ trọng số bằng ít bit": 7,
}


def tok(s):
    return re.findall(r"\w+", s.lower())


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.docs = [tok(d) for d in docs]
        self.k1, self.b = k1, b
        self.avg = sum(map(len, self.docs)) / len(self.docs)
        df = Counter(t for d in self.docs for t in set(d))
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def scores(self, query):
        q, out = tok(query), []
        for d in self.docs:
            tf, s = Counter(d), 0.0
            for t in q:
                if t in tf:
                    f = tf[t]
                    s += (
                        self.idf[t]
                        * f
                        * (self.k1 + 1)
                        / (f + self.k1 * (1 - self.b + self.b * len(d) / self.avg))
                    )
            out.append(s)
        return out


def top_k(scores, k):
    return sorted(range(len(scores)), key=lambda i: -scores[i])[:k]


def pack_context(ranked_chunks, budget_chars):
    """Chọn đoạn vừa ngân sách; tốt nhất ở đầu, tốt nhì ở cuối, còn lại ở giữa."""
    chosen, used = [], 0
    for c in ranked_chunks:
        if used + len(c) <= budget_chars:
            chosen.append(c)
            used += len(c)
    return chosen[0::2] + chosen[1::2][::-1]


bm25 = BM25(DOCS)
hits = {1: 0, 3: 0}
for q, gold in QUERIES.items():
    ranking = top_k(bm25.scores(q), 3)
    hits[1] += ranking[0] == gold
    hits[3] += gold in ranking
print(f"BM25: recall@1 = {hits[1]}/{len(QUERIES)}, recall@3 = {hits[3]}/{len(QUERIES)}")

scores = bm25.scores("lãi suất tiền gửi có kỳ hạn")
ranked = [DOCS[i] for i in top_k(scores, 4) if scores[i] > 0]
for pos, c in enumerate(pack_context(ranked, 400)):
    print(f"vị trí {pos}: {c[:48]}...")
```

Kết quả khi chạy (2026-12-01):

```
BM25: recall@1 = 5/5, recall@3 = 5/5
vị trí 0: Tiền gửi tiết kiệm có kỳ hạn thường có lãi suất ...
vị trí 1: Docker đóng gói ứng dụng cùng thư viện phụ thuộc...
vị trí 2: Lãi suất cho vay phụ thuộc chính sách tiền tệ củ...
```

Kho 8 đoạn quá dễ nên recall 5/5; đừng suy ra hệ thật cũng dễ. Chú ý đoạn về Docker lọt vào ngữ cảnh chỉ vì chung từ "có" với câu hỏi: từ dừng (stopword) chưa được loại làm nhiễu truy xuất, một lỗi thật trong hệ thật.

## Trong production

- **Đo từng tầng**: recall@k của truy xuất, độ trung thực của câu trả lời với ngữ cảnh, và đúng sai cuối cùng. Một con số cuối cùng không chỉ ra tầng lỗi.
- **Bộ đánh giá truy xuất riêng**: cặp (câu hỏi, đoạn đúng) từ log thật; rẻ hơn chấm cả câu trả lời.
- **Metadata và lọc**: lọc theo quyền truy cập, ngày, nguồn trước khi xếp hạng; đừng để rò rỉ tài liệu người dùng không được xem.
- **Cập nhật chỉ mục**: có quy trình thêm/xóa/cập nhật tài liệu và đánh dấu phiên bản embedding khi đổi mô hình.
- **Chi phí**: số đoạn đưa vào ngữ cảnh nhân với số token là chi phí và độ trễ chính; thử giảm k và đo ảnh hưởng thay vì mặc định lớn.
- **Trích nguồn** hiển thị cho người dùng để họ kiểm chứng.

## Lỗi hay gặp

1. **Chỉ đánh giá câu trả lời cuối**, không biết lỗi nằm ở truy xuất hay sinh.
2. **Chia đoạn cố định theo ký tự**, cắt đôi bảng, mã hoặc câu.
3. **Nhồi nhiều đoạn nhất có thể** vào ngữ cảnh; nhiễu tăng và thông tin giữa bị bỏ sót.
4. **Không xử lý trường hợp không có đáp án**, mô hình bịa từ ngữ cảnh lạc đề.
5. **Quên kiểm soát quyền truy cập** ở tầng truy xuất.

## Câu hỏi phỏng vấn thường gặp

1. **RAG giải quyết gì mà fine-tune không giải quyết tốt?** Gợi ý: cập nhật kiến thức không huấn luyện lại, trích nguồn, kiểm soát quyền truy cập; fine-tune thiên về hành vi/văn phong.
2. **Gỡ lỗi RAG trả lời sai thế nào?** Gợi ý: tách tầng, đo recall@k, kiểm tra ngữ cảnh thực tế đưa vào, kiểm tra mô hình có bám ngữ cảnh không.
3. **Vì sao thứ tự các đoạn trong prompt quan trọng?** Gợi ý: Lost in the Middle; đặt đoạn tốt nhất ở đầu/cuối, giảm số đoạn.
