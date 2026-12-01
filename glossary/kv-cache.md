---
term: KV cache
aliases: [key-value cache, kv-cache]
definition: "Bộ nhớ đệm lưu key và value của attention cho các token đã xử lý, để mỗi token mới không phải tính lại toàn bộ ngữ cảnh trước đó."
tags: [inference, kv-cache, attention]
sources:
  - title: "Hugging Face Transformers: Caching (kv cache)"
    url: "https://huggingface.co/docs/transformers/main/en/kv_cache"
    kind: official
related_lessons: []
---

Dung lượng KV cache tăng tuyến tính theo độ dài ngữ cảnh và kích thước batch, nên với ngữ cảnh dài nó có thể lớn hơn cả trọng số mô hình.
