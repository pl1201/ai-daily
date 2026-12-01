---
title: "Observability cho ứng dụng LLM: trace, độ trễ đuôi và chi phí theo token"
track: mlops
order: 5
level: intermediate
prerequisites: [llm-engineering/tool-calling-and-agent-loop]
est_minutes: 9
tags: [observability, tracing, opentelemetry, llm, cost, latency, monitoring]
sources:
  - title: "OpenTelemetry: Semantic conventions for generative AI"
    url: "https://opentelemetry.io/docs/specs/semconv/gen-ai/"
    kind: official
    note: "Quy ước tên thuộc tính cho span/metric của lời gọi LLM; trạng thái quy ước có thể đổi, xem phiên bản hiện hành."
  - title: "OpenTelemetry documentation"
    url: "https://opentelemetry.io/docs/"
    kind: official
quiz:
  - q: "Vì sao ứng dụng LLM nên theo dõi p95/p99 của độ trễ thay vì chỉ trung bình?"
    options:
      - "Vì trung bình luôn sai"
      - "Vì độ trễ có đuôi dài; một phần nhỏ yêu cầu rất chậm là thứ người dùng thấy và làm hỏng SLO, mà trung bình che giấu"
      - "Vì p95 luôn thấp hơn trung bình"
      - "Vì LLM không có độ trễ"
    answer: 1
    explain: "Độ trễ LLM phụ thuộc độ dài đầu ra, hàng đợi và thử lại, nên phân phối lệch phải. Phân vị cao phản ánh trải nghiệm xấu nhất mà người dùng gặp."
  - q: "Chi phí một lời gọi LLM thường tính thế nào và cần ghi gì vào span để theo dõi?"
    options:
      - "Theo thời gian thực hiện"
      - "Theo số token vào và token ra nhân đơn giá tương ứng của mô hình; cần ghi tên mô hình và số token vào/ra"
      - "Cố định theo lời gọi"
      - "Theo số ký tự của prompt"
    answer: 1
    explain: "Nhà cung cấp thường tính token vào và ra với giá khác nhau (và khác theo mô hình). Ghi mô hình và số token để tính chi phí cho từng tính năng, người dùng, phiên bản prompt."
  - q: "Điều nào nên cẩn thận khi ghi nội dung prompt/response vào trace?"
    options:
      - "Không có gì cần cẩn thận"
      - "Có thể chứa dữ liệu cá nhân hoặc bí mật; cần che/ẩn danh, kiểm soát truy cập và thời gian lưu"
      - "Chỉ tốn dung lượng"
      - "Làm mô hình chậm hơn mười lần"
    answer: 1
    explain: "Prompt và đáp án thường chứa thông tin nhạy cảm. Mặc định nên không lưu nội dung, hoặc lưu có che dữ liệu, giới hạn truy cập và thời hạn xóa."
status: draft
last_verified: null
---

## Vì sao cần biết

Ứng dụng LLM thất bại theo cách khó thấy: câu trả lời chậm bất thường, chi phí tăng gấp ba sau khi sửa một prompt, agent lặp vòng và đốt token, một công cụ lỗi nhưng mô hình nói lưu loát như không có gì. Không có **trace** (vết của từng bước) và **chỉ số** (độ trễ, lỗi, token, chi phí), bạn gỡ lỗi bằng đoán. [Observability](/glossary/observability) là nền để trả lời "chuyện gì xảy ra với yêu cầu này, và tốn bao nhiêu?".

## Trực giác

Một đơn hàng đi qua nhiều trạm (nhận, kiểm, đóng gói, giao). Mã vận đơn cho bạn biết nó đang ở đâu và mỗi trạm mất bao lâu. Trace là mã vận đơn của yêu cầu LLM: mỗi lời gọi mô hình, tra cứu, công cụ là một trạm (span) có thời gian, trạng thái và thuộc tính.

## Cơ chế chi tiết

**Ba loại tín hiệu**: *trace* (cây các span của một yêu cầu), *metric* (số liệu tổng hợp theo thời gian), *log* (sự kiện rời). OpenTelemetry là chuẩn mở cho cả ba; nó cũng có **quy ước ngữ nghĩa cho generative AI** thống nhất tên thuộc tính (mô hình, token vào/ra, v.v.) để công cụ khác nhau hiểu cùng một dữ liệu (kiểm tra tên thuộc tính ở phiên bản hiện hành vì quy ước còn thay đổi).

**Span cho LLM nên có**: tên và nhà cung cấp mô hình, số token vào/ra, độ trễ (và nếu stream, thời gian tới token đầu), lý do kết thúc, lỗi/thử lại, phiên bản prompt, định danh tính năng/người dùng (đã ẩn danh).

**Cây trace của một agent**: yêu cầu → (gọi LLM → công cụ A → gọi LLM → công cụ B → gọi LLM). Cấu trúc này cho thấy nút thắt (công cụ chậm hay mô hình chậm) và vòng lặp bất thường.

**Chỉ số cốt lõi**
- Độ trễ: p50/p95/p99, TTFT cho stream.
- Lỗi: tỉ lệ lỗi, timeout, rate-limit, thử lại.
- Token: vào/ra theo tính năng.
- **Chi phí** = token_vào × giá_vào + token_ra × giá_ra (đơn giá theo mô hình).
- Chất lượng: điểm đánh giá tự động trên mẫu lưu lượng, phản hồi người dùng.

```mermaid
flowchart TD
  U[Yêu cầu người dùng] --> S0[Span gốc: /chat]
  S0 --> S1[Span: truy xuất]
  S0 --> S2[Span: LLM lần 1\nmô hình, token vào/ra]
  S2 --> S3[Span: công cụ search]
  S0 --> S4[Span: LLM lần 2]
  S1 & S2 & S3 & S4 --> C[(Collector OpenTelemetry)]
  C --> M[Chỉ số: p95, lỗi, chi phí]
  C --> T[Kho trace]
  M --> AL[Cảnh báo theo SLO]
```

## Ví dụ chạy được

Thuần Python (CPU): decorator ghi span (độ trễ, token, chi phí, lỗi), chạy 200 lời gọi giả cho hai mô hình rồi tổng hợp p50/p95, tỉ lệ lỗi và chi phí. Giá là **giả định minh họa**, hãy thay bằng bảng giá thật của bạn:

```python
import functools, random, time

PRICE_PER_1K = {
    "nhỏ": {"in": 0.0002, "out": 0.0006},
    "lớn": {"in": 0.003, "out": 0.015},
}  # GIẢ ĐỊNH, USD
SPANS = []


def traced(name, model):
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            t0 = time.perf_counter()
            span = {"name": name, "model": model, "error": None}
            try:
                out = fn(*args, **kwargs)
                span.update(tokens_in=out["tokens_in"], tokens_out=out["tokens_out"])
                return out
            except Exception as exc:
                span.update(tokens_in=0, tokens_out=0, error=type(exc).__name__)
                raise
            finally:
                span["latency_ms"] = (time.perf_counter() - t0) * 1000
                price = PRICE_PER_1K[model]
                span["cost_usd"] = (
                    span["tokens_in"] / 1000 * price["in"]
                    + span["tokens_out"] / 1000 * price["out"]
                )
                SPANS.append(span)

        return wrapper

    return deco


random.seed(0)


def fake_call(model, fail_rate):
    def call():
        time.sleep(0.001 * random.choice([1, 1, 1, 2, 8]))  # đuôi dài: thỉnh thoảng chậm
        if random.random() < fail_rate:
            raise TimeoutError("quá thời gian")
        return {"tokens_in": random.randint(200, 1500), "tokens_out": random.randint(50, 600)}

    return call


for model, rate in (("nhỏ", 0.02), ("lớn", 0.05)):
    fn = traced("chat", model)(fake_call(model, rate))
    for _ in range(200):
        try:
            fn()
        except TimeoutError:
            pass


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


for model in ("nhỏ", "lớn"):
    s = [x for x in SPANS if x["model"] == model]
    lat = [x["latency_ms"] for x in s]
    errs = sum(1 for x in s if x["error"]) / len(s)
    cost = sum(x["cost_usd"] for x in s)
    print(
        f"mô hình {model:<4}: p50={pct(lat, 0.5):5.1f}ms p95={pct(lat, 0.95):5.1f}ms | lỗi {errs:.1%} | chi phí ${cost:.3f} / {len(s)} lượt"
    )
```

Kết quả khi chạy (2026-12-01):

```
mô hình nhỏ : p50=  1.6ms p95=  8.4ms | lỗi 1.5% | chi phí $0.069 / 200 lượt
mô hình lớn : p50=  1.6ms p95=  8.5ms | lỗi 8.0% | chi phí $1.376 / 200 lượt
```

Chú ý p50 chỉ 1,6 ms nhưng p95 gấp 5 lần (đuôi dài do phân phối thời gian ngủ tự đặt), và chi phí mô hình "lớn" gấp khoảng 20 lần với cùng 200 lượt. Độ trễ ở đây dựa trên thời gian ngủ giả lập nên con số p50/p95 lệch nhẹ giữa các lần chạy (chi phí và tỉ lệ lỗi thì cố định theo seed). Độ trễ này là giả lập; mục đích là minh họa cách ghi và tổng hợp, không đo mô hình thật. Với hệ thật, dùng SDK OpenTelemetry thay cho decorator tự viết để span đi vào bộ thu thập chuẩn.

## Trong production

- **Mọi lời gọi LLM đi qua một cổng** (client bọc) tự động ghi span và chỉ số; không để từng nơi tự ghi.
- **Gắn nhãn chi phí** theo tính năng, người dùng/tenant, phiên bản prompt để biết thay đổi nào đội chi phí.
- **Cảnh báo theo [SLO](/glossary/slo)** (độ trễ p95, tỉ lệ lỗi) và theo **ngân sách chi phí**/ngày.
- **Quyền riêng tư**: mặc định không lưu nội dung prompt/response; nếu cần để gỡ lỗi, che dữ liệu nhạy cảm, giới hạn truy cập và thời gian lưu.
- **Lấy mẫu trace**: lưu toàn bộ trace lỗi/chậm, lấy mẫu phần còn lại để kiểm soát chi phí lưu trữ.
- **Liên kết với chất lượng**: gắn điểm đánh giá hoặc phản hồi người dùng vào trace để tìm mẫu lỗi.

## Lỗi hay gặp

1. **Chỉ theo dõi trung bình**, bỏ lỡ đuôi dài.
2. **Không ghi token**, nên không giải thích được vì sao hóa đơn tăng.
3. **Lưu toàn bộ prompt/đáp án thô** vào hệ thống log có nhiều người truy cập.
4. **Trace bị đứt** giữa các dịch vụ vì không truyền ngữ cảnh trace.
5. **Cảnh báo theo giá trị tức thời** gây nhiễu; dùng cửa sổ và SLO.

## Câu hỏi phỏng vấn thường gặp

1. **Bạn theo dõi những gì ở một dịch vụ LLM?** Gợi ý: trace theo yêu cầu, độ trễ p95/p99, lỗi/thử lại, token và chi phí, chất lượng; gắn tính năng và phiên bản prompt.
2. **Làm sao điều tra "chi phí tăng gấp ba tuần này"?** Gợi ý: chi phí theo tính năng/prompt/mô hình, token vào/ra, số lần lặp của agent, thử lại, ngữ cảnh dài ra.
3. **Rủi ro khi lưu nội dung prompt trong trace?** Gợi ý: dữ liệu nhạy cảm; che, kiểm soát truy cập, hạn lưu, lấy mẫu.
