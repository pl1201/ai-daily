---
title: "Dockerfile cho ứng dụng ML/AI: image nhỏ, build nhanh, chạy không root"
track: devops-sre
order: 1
level: intermediate
prerequisites: []
est_minutes: 8
tags: [docker, dockerfile, containers, build-cache, security, multi-stage]
sources:
  - title: "Docker: Building best practices"
    url: "https://docs.docker.com/build/building/best-practices/"
    kind: official
    note: "Nguồn của các quy tắc trong bài: ghim image gốc, dọn apt, thứ tự lớp, .dockerignore, USER."
  - title: "Docker: Multi-stage builds"
    url: "https://docs.docker.com/build/building/multi-stage/"
    kind: official
quiz:
  - q: "Vì sao nên COPY tệp khai báo phụ thuộc (requirements.txt) và cài đặt TRƯỚC khi COPY toàn bộ mã nguồn?"
    options:
      - "Vì Docker bắt buộc thứ tự này"
      - "Vì Docker cache theo từng lớp; nếu chỉ mã đổi mà lớp cài phụ thuộc không đổi thì bước cài (chậm) được dùng lại"
      - "Vì COPY . . không chạy được"
      - "Vì requirements.txt cần quyền root"
    answer: 1
    explain: "Thay đổi ở một lớp vô hiệu hóa cache của mọi lớp sau nó. Đặt phần ít đổi (phụ thuộc) trước phần hay đổi (mã) giữ được cache cho bước cài tốn nhiều phút."
  - q: "`FROM python:latest` có vấn đề gì?"
    options:
      - "Không có vấn đề"
      - "Phiên bản gốc thay đổi theo thời gian nên build không tái lập được và có thể hỏng bất ngờ; nên ghim phiên bản (hoặc digest)"
      - "latest luôn nhỏ nhất"
      - "latest không chạy được trên Linux"
    answer: 1
    explain: "Docker khuyến nghị cân nhắc ghim phiên bản image gốc. Cùng Dockerfile mà build hôm nay và tháng sau có thể ra hai image khác nhau."
  - q: "Chạy container bằng root có rủi ro gì và cách giảm?"
    options:
      - "Không có rủi ro"
      - "Nếu tiến trình bị khai thác, kẻ tấn công có quyền cao trong container; tạo người dùng không đặc quyền và dùng USER"
      - "Root làm container chậm hơn"
      - "Chỉ rủi ro khi dùng GPU"
    answer: 1
    explain: "Tài liệu Docker: nếu dịch vụ chạy được không cần đặc quyền thì dùng USER chuyển sang người dùng không phải root."
status: draft
last_verified: null
---

## Vì sao cần biết

Container là đơn vị triển khai chuẩn cho dịch vụ ML: cùng image chạy ở laptop, CI và production. Nhưng một Dockerfile viết vội cho ra image vài GB, build 10 phút mỗi lần đổi một dòng mã, chạy bằng root và không tái lập được. Vài quy tắc nhỏ (thứ tự lớp, ghim phiên bản, không root) cắt phần lớn các vấn đề đó. Với image ML còn thêm yếu tố riêng: thư viện lớn (PyTorch), CUDA, và trọng số mô hình.

## Trực giác

Image là chồng các lớp "ảnh chụp"; mỗi lệnh `RUN`/`COPY` thêm một lớp. Docker dùng lại lớp nào không đổi cho tới điểm đầu tiên có thay đổi, rồi dựng lại mọi thứ phía sau. Vì vậy hãy xếp lớp theo **mức độ hay đổi**: ít đổi ở trên (hệ điều hành, thư viện), hay đổi ở dưới (mã của bạn).

## Cơ chế chi tiết

Các quy tắc từ tài liệu best practices của Docker:

1. **Ghim image gốc** (`python:3.12-slim`, tốt hơn là kèm digest) để build tái lập; dùng `--pull` khi cần bản vá mới. Chọn biến thể nhỏ (slim) giảm bề mặt tấn công và kích thước.
2. **[Multi-stage](/glossary/multi-stage-build) build**: giai đoạn "build" có trình biên dịch và công cụ; giai đoạn "runtime" chỉ chép kết quả cần chạy. Image cuối nhỏ và sạch.
3. **Thứ tự lớp tối ưu cache**: `COPY requirements.txt` rồi `RUN pip install`, sau đó mới `COPY . .`.
4. **Dọn trong cùng lớp**: `apt-get update && apt-get install -y --no-install-recommends ... && rm -rf /var/lib/apt/lists/*` trong một `RUN`, vì xóa ở lớp sau không thu nhỏ lớp trước.
5. **`.dockerignore`** loại `.git`, dữ liệu, môi trường ảo khỏi ngữ cảnh build (nhanh hơn, không lộ bí mật).
6. **`USER` không phải root**: tạo người dùng riêng; nếu dịch vụ chạy được không đặc quyền thì dùng nó.
7. **Không đưa bí mật vào image**: mỗi lớp lưu lại nội dung; dùng secret mount của BuildKit hoặc nhận lúc chạy.
8. **ADD vs COPY**: dùng `COPY` cho tệp cục bộ (`ADD` có hành vi phụ như giải nén/tải URL).

**Đặc thù ML.** Không nhúng trọng số lớn vào image nếu có cách tốt hơn (volume, tải lúc khởi động từ kho artifact); image CUDA dựa trên image gốc phù hợp phiên bản driver/CUDA; ghim phiên bản thư viện (lockfile) vì các gói như PyTorch rất nhạy phiên bản.

```mermaid
flowchart LR
  subgraph Build[Giai đoạn build]
    B1[FROM python:3.12 AS build] --> B2[Cài compiler, build wheel]
  end
  subgraph Runtime[Giai đoạn runtime]
    R1[FROM python:3.12-slim] --> R2[COPY wheel từ build]
    R2 --> R3[COPY requirements -> pip install]
    R3 --> R4[COPY mã nguồn]
    R4 --> R5[USER app + HEALTHCHECK]
  end
  B2 -->|chỉ chép kết quả| R2
```

## Ví dụ chạy được

Thuần Python (CPU): một linter nhỏ kiểm tra vài quy tắc ở trên trên hai Dockerfile mẫu. Đây là công cụ minh họa, không thay hadolint hay `docker build --check`:

```python
import re

BAD = """\
FROM python:latest
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
RUN apt-get update && apt-get install -y curl
ADD config.yaml /app/config.yaml
CMD ["python", "app.py"]
"""

GOOD = """\
FROM python:3.12-slim AS base
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends curl \\
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --no-log-init -r app
USER app
HEALTHCHECK CMD curl -f http://localhost:8000/health || exit 1
CMD ["python", "app.py"]
"""


def lint(dockerfile):
    lines = [
        l.strip()
        for l in dockerfile.replace("\\\n", " ").splitlines()
        if l.strip() and not l.startswith("#")
    ]
    findings = []
    for l in lines:
        if l.upper().startswith("FROM"):
            image = l.split()[1]
            if ":" not in image or image.endswith(":latest"):
                findings.append(("CAO", f"image gốc không ghim phiên bản: {image}"))
        if re.match(r"RUN .*apt-get install", l):
            if "--no-install-recommends" not in l:
                findings.append(("TB", "apt-get install thiếu --no-install-recommends"))
            if "/var/lib/apt/lists" not in l:
                findings.append(("TB", "không dọn /var/lib/apt/lists trong cùng lớp RUN"))
        if l.upper().startswith("ADD ") and not re.search(r"https?://|\.tar", l):
            findings.append(("THẤP", "dùng COPY thay ADD cho tệp cục bộ"))
    idx = [
        next((i for i, l in enumerate(lines) if k(l)), None)
        for k in (
            lambda l: l.upper().startswith("COPY . "),
            lambda l: re.match(r"RUN .*pip install", l) is not None,
        )
    ]
    copy_all, install = idx
    if copy_all is not None and install is not None and copy_all < install:
        findings.append(
            ("TB", "COPY . trước khi cài phụ thuộc: mọi thay đổi mã làm mất bộ nhớ đệm lớp cài đặt")
        )
    if not any(l.upper().startswith("USER ") for l in lines):
        findings.append(("CAO", "không có USER: container chạy bằng root"))
    if not any(l.upper().startswith("HEALTHCHECK") for l in lines):
        findings.append(("THẤP", "không có HEALTHCHECK"))
    return findings


for name, text in (("Dockerfile xấu", BAD), ("Dockerfile tốt", GOOD)):
    result = lint(text)
    print(f"== {name}: {len(result)} phát hiện")
    for level, msg in result:
        print(f"   [{level}] {msg}")
```

Kết quả khi chạy (2026-12-01):

```
== Dockerfile xấu: 7 phát hiện
   [CAO] image gốc không ghim phiên bản: python:latest
   [TB] apt-get install thiếu --no-install-recommends
   [TB] không dọn /var/lib/apt/lists trong cùng lớp RUN
   [THẤP] dùng COPY thay ADD cho tệp cục bộ
   [TB] COPY . trước khi cài phụ thuộc: mọi thay đổi mã làm mất bộ nhớ đệm lớp cài đặt
   [CAO] không có USER: container chạy bằng root
   [THẤP] không có HEALTHCHECK
== Dockerfile tốt: 0 phát hiện
```

Ghi chú trung thực: Docker daemon trên máy tác giả không chạy khi viết bài nên **chưa chạy `docker build`** cho các Dockerfile mẫu; phần chạy được ở đây là linter. Khi có Docker, thử `docker build --check .` (kiểm tra build) và `docker build --pull -t demo:dev .`, rồi đo kích thước bằng `docker image ls`.

## Trong production

- **Quét lỗ hổng** image trong CI và cập nhật image gốc định kỳ; ghim phiên bản không có nghĩa là không bao giờ cập nhật.
- **Image GPU**: chọn gốc khớp CUDA của driver trên node; kiểm tra bằng bài kiểm thử khởi động ngắn (nạp một mô hình nhỏ).
- **Cache trong CI**: dùng cache của BuildKit để build nhanh giữa các lần chạy.
- **Chữ ký và nguồn gốc**: ký image, ghi lại digest đã triển khai (liên kết với [registry](/glossary/model-registry) mô hình).
- **Cấu hình bằng biến môi trường/secret** chứ không nướng vào image.
- **Kích thước**: theo dõi như một chỉ số; image 8 GB làm kéo chậm tự động mở rộng.

## Lỗi hay gặp

1. **`latest`** ở mọi nơi.
2. **`COPY . .` trên cùng** nên mỗi lần sửa mã cài lại toàn bộ phụ thuộc.
3. **Xóa tệp ở lớp sau** mà tưởng làm image nhỏ đi.
4. **Bí mật trong `ENV`/`ARG`** vẫn nằm trong lịch sử lớp.
5. **Không có `.dockerignore`**, đẩy cả `.git` và dữ liệu vào ngữ cảnh build.

## Câu hỏi phỏng vấn thường gặp

1. **Làm sao tối ưu thời gian build một image ML?** Gợi ý: thứ tự lớp, cache BuildKit, multi-stage, lockfile, `.dockerignore`.
2. **Multi-stage build giải quyết gì?** Gợi ý: tách công cụ build khỏi runtime; image cuối nhỏ và ít bề mặt tấn công.
3. **Vì sao không chạy container bằng root?** Gợi ý: giảm tác động khi bị khai thác; tạo người dùng riêng, USER.
