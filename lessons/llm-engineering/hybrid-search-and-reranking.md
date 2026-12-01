---
title: "Truy xuất lai (BM25 + vector) và xếp hạng lại"
track: llm-engineering
order: 2
level: intermediate
prerequisites: [llm-engineering/rag-pipeline-design]
est_minutes: 10
tags: [hybrid-search, rrf, reranking, bm25, dense-retrieval, retrieval]
sources:
  - title: "Elastic: Reciprocal rank fusion"
    url: "https://www.elastic.co/docs/reference/elasticsearch/rest-apis/reciprocal-rank-fusion"
    kind: official
    note: "Cài đặt RRF thực tế trong một công cụ tìm kiếm; xem tham số rank_constant."
  - title: "When Is Additional Retrieval Worthwhile? A Cost-Aware Study of Evidence Gain and Answer Reliability in RAG"
    url: "https://arxiv.org/abs/2610.37358"
    kind: paper
    published: 2026-10-27
    note: "Preprint mới, chưa bình duyệt. Theo abstract: so chính sách dense+rerank với truy xuất lai từ vựng-dense theo chi phí."
  - title: "BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models"
    url: "https://arxiv.org/abs/2104.08663"
    kind: paper
    published: 2021-04-17
  - title: "ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT"
    url: "https://arxiv.org/abs/2004.12832"
    kind: paper
    published: 2020-04-27
  - title: "Dense Passage Retrieval for Open-Domain Question Answering"
    url: "https://arxiv.org/abs/2004.04906"
    kind: paper
    published: 2020-04-10
quiz:
  - q: "Theo BEIR, BM25 có đặc điểm gì đáng chú ý?"
    options:
      - "Luôn kém mọi mô hình neural"
      - "Là baseline mạnh và bền vững khi đánh giá zero-shot trên nhiều miền"
      - "Chỉ dùng cho tiếng Anh"
      - "Cần huấn luyện cho từng miền"
    answer: 1
    explain: "Abstract của BEIR kết luận BM25 là baseline bền vững; xếp hạng lại và late-interaction cho kết quả zero-shot trung bình tốt nhất nhưng tốn tính toán cao."
  - q: "Reciprocal Rank Fusion (RRF) kết hợp hai danh sách xếp hạng bằng công thức nào?"
    options:
      - "Trung bình cộng điểm gốc"
      - "Tổng 1/(k + hạng) của mỗi tài liệu qua các danh sách"
      - "Lấy tối đa điểm gốc"
      - "Nhân điểm gốc với nhau"
    answer: 1
    explain: "RRF chỉ dùng hạng, không dùng điểm, nên không cần chuẩn hóa thang điểm khác nhau giữa BM25 và cosine. Hằng số k làm giảm ảnh hưởng của vài hạng đầu."
  - q: "Vì sao thường truy xuất rộng (top-50/100) rồi mới xếp hạng lại (top-5) thay vì dùng xếp hạng lại cho cả kho?"
    options:
      - "Vì xếp hạng lại kém chính xác"
      - "Vì mô hình xếp hạng lại (cross-encoder) phải đọc từng cặp truy vấn-tài liệu nên rất tốn, chỉ áp dụng cho tập ứng viên nhỏ"
      - "Vì kho chỉ chứa 100 tài liệu"
      - "Vì xếp hạng lại không dùng GPU"
    answer: 1
    explain: "ColBERT nhắc đúng điểm này: mô hình xếp hạng sâu tăng chi phí hàng bậc độ lớn vì phải đưa từng cặp qua mạng lớn. Nên dùng bước 1 rẻ để thu hẹp ứng viên."
status: draft
last_verified: null
---

## Vì sao cần biết

Truy xuất vector ([embedding](/glossary/embedding)) hiểu nghĩa nhưng hụt với mã định danh, tên riêng, từ hiếm; [BM25](/glossary/bm25) khớp từ khóa chính xác nhưng không hiểu từ đồng nghĩa hay lỗi gõ. Dùng cả hai rồi hợp nhất, và thêm một tầng [xếp hạng lại](/glossary/reranking) cho top ứng viên, là công thức phổ biến cho chất lượng truy xuất tốt trong [RAG](/glossary/rag). Biết khi nào đáng làm và đo bằng gì tránh chi phí thừa.

## Trực giác

Hai thủ thư với sở trường khác nhau: một người tra mục lục từ khóa (nhanh, chính xác nhưng cứng nhắc), một người hiểu ý bạn muốn nói (linh hoạt nhưng đôi khi lạc đề). Bạn hỏi cả hai, **gộp ý kiến bằng thứ hạng mỗi người đề xuất** (không cần so điểm hai thang khác nhau), rồi nhờ một chuyên gia kỹ tính đọc kỹ vài ứng viên cuối cùng.

## Cơ chế chi tiết

**BM25** (từ vựng): điểm tăng theo tần suất từ trong tài liệu (bão hòa) và độ hiếm của từ, hiệu chỉnh theo độ dài. Theo BEIR, BM25 là baseline bền vững khi đánh giá zero-shot trên nhiều miền.

**Dense retrieval**: mã hóa câu hỏi và đoạn thành vector rồi so tương đồng. DPR cho thấy bộ truy xuất dense chỉ dùng biểu diễn học được vượt BM25 (Lucene) 9-19 điểm phần trăm tuyệt đối về độ chính xác top-20 trên các bộ QA mở mà họ thử; kết quả phụ thuộc miền, nên cần đo trên dữ liệu của bạn.

**Hợp nhất bằng [RRF](/glossary/reciprocal-rank-fusion).** Với mỗi danh sách, tài liệu ở hạng `r` nhận `1/(k + r)`; cộng qua các danh sách. Chỉ dùng hạng nên không cần chuẩn hóa điểm; `k` thường chọn cỡ vài chục (công cụ có tham số riêng, xem tài liệu Elastic).

**Xếp hạng lại (rerank).** Cross-encoder đọc cặp (câu hỏi, đoạn) cùng lúc nên chính xác hơn nhưng đắt: ColBERT nhấn mạnh các mô hình xếp hạng dựa trên LM "increase computational cost by orders of magnitude" vì phải đưa từng cặp qua mạng lớn. ColBERT đề xuất *late interaction*: mã hóa riêng, tương tác nhẹ sau cùng. Theo BEIR, xếp hạng lại và late-interaction cho trung bình zero-shot tốt nhất nhưng tốn tính toán.

```mermaid
flowchart LR
  Q[Câu hỏi] --> B[BM25 top-50]
  Q --> V[Vector top-50]
  B --> F[RRF: Σ 1/(k+hạng)]
  V --> F
  F --> R[Cross-encoder\nxếp hạng lại top-20]
  R --> T[Top-5 vào ngữ cảnh]
```

**Có phải luôn nên làm thêm?** Preprint trong Đọc thêm xét chính sách hai hành động (dense+rerank hay truy xuất lai) theo chi phí và gợi ý rằng đôi khi bước truy xuất tốn kém hơn không đáng cho một số câu hỏi. Hãy đo giá trị biên của từng tầng trên dữ liệu của bạn.

## Ví dụ chạy được

Thuần Python (CPU). Mô phỏng hai bộ truy xuất: BM25 (đã bỏ dấu) và khớp n-gram ký tự (thay thế đơn giản cho embedding, bắt được lỗi gõ), rồi hợp nhất bằng RRF trên 12 truy vấn có lỗi gõ và mất dấu:

```python
import math, re, unicodedata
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
QUERIES = [
    ("thủ đô Việt Nam", 0),
    ("pho mon an ha noi", 1),
    ("lai suat gui tiet kiem", 3),
    ("kubernets lapp lcih", 6),
    ("dockr dong goi ungdung", 5),
    ("quantizaton giam bit", 7),
    ("chinh sach tien te", 4),
    ("sông Hồng", 0),
    ("nuoc dung ninh xuong", 1),
    ("lap lich container tren node", 6),
    ("mekong ra bien", 2),
    ("hanoi pho", 1),
]


def strip_accents(s):
    s = s.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def tok(s):
    return re.findall(r"\w+", strip_accents(s).lower())


def bm25_scores(docs, query, k1=1.5, b=0.75):
    D = [tok(d) for d in docs]
    avg = sum(map(len, D)) / len(D)
    df = Counter(t for d in D for t in set(d))
    out = []
    for d in D:
        tf, s = Counter(d), 0.0
        for t in tok(query):
            if t in tf:
                idf = math.log(1 + (len(D) - df[t] + 0.5) / (df[t] + 0.5))
                s += idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * len(d) / avg))
        out.append(s)
    return out


def char_ngrams(s, n=3):
    s = " " + strip_accents(s.lower()) + " "
    return Counter(s[i : i + n] for i in range(len(s) - n + 1))


def cosine(a, b):
    dot = sum(a[k] * b.get(k, 0) for k in a)
    na, nb = math.sqrt(sum(v * v for v in a.values())), math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


def ngram_scores(docs, query):
    q = char_ngrams(query)
    return [cosine(q, char_ngrams(d)) for d in docs]


def ranks(scores):
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    return {doc: r for r, doc in enumerate(order, start=1)}


def rrf(score_lists, k=60):
    fused = [0.0] * len(score_lists[0])
    for scores in score_lists:
        for doc, r in ranks(scores).items():
            fused[doc] += 1 / (k + r)
    return fused


def recall_at(scorer, k):
    return sum(
        gold in sorted(range(len(DOCS)), key=lambda i: -scorer(q)[i])[:k] for q, gold in QUERIES
    )


lex = lambda q: bm25_scores(DOCS, q)
sem = lambda q: ngram_scores(DOCS, q)
hyb = lambda q: rrf([lex(q), sem(q)])
n = len(QUERIES)
for name, f in (("BM25 (từ vựng)", lex), ("n-gram ký tự", sem), ("RRF kết hợp", hyb)):
    print(f"{name:<16} recall@1 = {recall_at(f, 1)}/{n}   recall@3 = {recall_at(f, 3)}/{n}")
```

Kết quả khi chạy (2026-12-01):

```
BM25 (từ vựng)   recall@1 = 11/12   recall@3 = 11/12
n-gram ký tự     recall@1 = 11/12   recall@3 = 12/12
RRF kết hợp      recall@1 = 11/12   recall@3 = 12/12
```

Đọc kết quả trung thực: mỗi hệ sai ở một truy vấn khác nhau (BM25 sai ở truy vấn gõ sai hoàn toàn "kubernets lapp lcih", n-gram sai ở "sông Hồng"); RRF đạt mức tốt nhất của hai hệ ở recall@3 mà không cần biết trước hệ nào hơn, nhưng chưa vượt ở recall@1 trong bộ nhỏ 12 truy vấn này. Đây là kho đồ chơi và n-gram ký tự không phải embedding thật; lợi ích thật cần đo trên dữ liệu của bạn.

## Trong production

- **Đo trước khi thêm tầng**: recall@k của BM25, dense, hybrid trên bộ truy vấn thật; thêm rerank chỉ khi nó nâng chỉ số cuối cùng đủ đáng so với độ trễ và chi phí.
- **Số ứng viên**: thu rộng (50-100) ở bước 1, rerank 10-30, đưa 3-8 vào ngữ cảnh; điều chỉnh bằng đo.
- **Độ trễ**: cross-encoder chạy trên GPU hoặc mô hình nhỏ; đặt ngân sách thời gian cho toàn tầng.
- **Từ vựng chuyên ngành, mã, tên riêng**: BM25 hoặc tìm kiếm từ khóa giữ vai trò quan trọng; kiểm tra bằng truy vấn có mã sản phẩm.
- **Tiếng Việt**: chuẩn hóa dấu và tách từ ảnh hưởng BM25; thử cả có dấu và không dấu.

## Lỗi hay gặp

1. **Cộng điểm BM25 với cosine** trực tiếp dù khác thang; dùng RRF hoặc chuẩn hóa cẩn thận.
2. **Rerank cả nghìn ứng viên** làm độ trễ vượt ngân sách.
3. **Không có bộ truy vấn đánh giá**, nên không biết tầng nào đáng giá.
4. **Đổi mô hình embedding mà không lập lại chỉ mục** hoặc trộn vector hai mô hình.
5. **Kết luận từ vài truy vấn** thay vì vài trăm.

## Câu hỏi phỏng vấn thường gặp

1. **Vì sao kết hợp BM25 với vector?** Gợi ý: bổ sung cho nhau (khớp chính xác vs. nghĩa); BM25 bền vững (BEIR), dense hiểu diễn đạt khác.
2. **RRF hoạt động thế nào, vì sao không cộng điểm?** Gợi ý: Σ 1/(k+hạng); chỉ dùng hạng nên miễn nhiễm khác thang điểm.
3. **Bi-encoder khác cross-encoder và late interaction ra sao?** Gợi ý: bi-encoder mã hóa riêng, rẻ; cross-encoder đọc cặp, chính xác, đắt; late interaction ở giữa (ColBERT).
