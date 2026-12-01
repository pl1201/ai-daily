---
title: "CI/CD với GitHub Actions: quyền tối thiểu, lịch chạy và triển khai an toàn"
track: devops-sre
order: 3
level: intermediate
prerequisites: []
est_minutes: 9
tags: [github-actions, ci-cd, security, permissions, scheduling, deployment]
sources:
  - title: "GitHub Actions documentation"
    url: "https://docs.github.com/en/actions"
    kind: official
  - title: "GitHub Docs: Security hardening for GitHub Actions"
    url: "https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions"
    kind: official
    note: "Nguồn của khuyến nghị ghim SHA và quyền tối thiểu cho GITHUB_TOKEN."
  - title: "GitHub Docs: Events that trigger workflows (schedule)"
    url: "https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows"
    kind: official
quiz:
  - q: "Vì sao nên đặt `permissions:` ở cấp workflow và chỉ cấp thêm quyền ghi cho job cần?"
    options:
      - "Để workflow chạy nhanh hơn"
      - "Để GITHUB_TOKEN có quyền tối thiểu: nếu một bước bị lợi dụng, thiệt hại bị giới hạn"
      - "Vì GitHub bắt buộc"
      - "Để tắt log"
    answer: 1
    explain: "Tài liệu bảo mật khuyên GITHUB_TOKEN chỉ nên có quyền ít nhất cần thiết. Mặc định rộng làm mọi action bên thứ ba trong job có nhiều quyền hơn mức cần."
  - q: "Workflow theo lịch (`schedule`) cần lưu ý điều gì?"
    options:
      - "Luôn chạy đúng giờ đến từng giây"
      - "Có thể bị trễ hoặc bỏ khi tải cao (đặc biệt đầu giờ) và chỉ chạy trên nhánh mặc định; ở repo public bị tự tắt sau thời gian dài không hoạt động"
      - "Chạy theo giờ địa phương"
      - "Không thể chạy tay"
    answer: 1
    explain: "Tài liệu nêu: schedule có thể trễ khi tải cao, chạy trên nhánh mặc định, tính theo UTC; repo public bị tắt lịch sau 60 ngày không có hoạt động. Vì vậy nên thêm workflow_dispatch và giám sát lần chạy gần nhất."
  - q: "Vì sao ghim action theo SHA đầy đủ an toàn hơn ghim theo tag?"
    options:
      - "SHA ngắn hơn"
      - "Tag có thể bị di chuyển sang mã khác; SHA là bất biến nên kẻ tấn công không thể đổi mã dưới tên cũ"
      - "SHA nhanh hơn"
      - "Tag không hợp lệ"
    answer: 1
    explain: "Tài liệu: ghim vào SHA giúp giảm rủi ro kẻ tấn công thêm backdoor vào repo của action; chỉ nên ghim theo tag khi tin tưởng người tạo. Cần công cụ (như Dependabot) để cập nhật SHA đều đặn."
status: draft
last_verified: null
---

## Vì sao cần biết

CI/CD là cách bạn đưa thay đổi lên production mà không phải nhớ từng bước. Nó cũng là một trong những bề mặt tấn công hấp dẫn nhất: workflow có quyền ghi vào repo, đọc secret và triển khai. Một vài thiết lập (quyền tối thiểu, ghim phiên bản, giới hạn thời gian, tách job) vừa làm pipeline đáng tin hơn vừa giảm thiệt hại khi có sự cố. Bài này lấy chính các workflow của dự án này làm ví dụ thật.

## Trực giác

Workflow là một nhân viên tạm thời nhận chìa khóa của bạn mỗi lần làm việc. Hãy đưa chìa khóa **đúng căn phòng cần** (permissions), ghi lại chính xác **người đó là ai** (ghim phiên bản action), đặt **giờ hết ca** (timeout), và đừng để hai ca chồng nhau làm trùng việc (concurrency).

## Cơ chế chi tiết

**Quyền của `GITHUB_TOKEN`.** Đặt `permissions:` ở cấp workflow ở mức thấp (ví dụ `contents: read`), rồi nâng quyền theo job (ví dụ job crawl cần `contents: write` để commit dữ liệu, job deploy cần `pages: write` và `id-token: write`). Khuyến nghị bảo mật của GitHub: nguyên tắc quyền tối thiểu.

**Ghim action.** Theo tài liệu hardening: ghim vào SHA commit đầy đủ giúp chống kẻ tấn công thêm backdoor vào repo của action; ghim theo tag chỉ nên khi bạn tin người tạo. Đánh đổi: SHA khó đọc và cần công cụ cập nhật (Dependabot cho GitHub Actions).

**Lịch chạy.** `schedule` dùng cú pháp cron theo UTC, chạy trên nhánh mặc định, tối thiểu mỗi 5 phút, **có thể bị trễ hoặc bỏ** khi tải cao (đầu giờ là giờ cao điểm), và ở repo public bị tự tắt sau 60 ngày không có hoạt động. Hệ quả thiết kế: chọn phút lệch (ví dụ `7 23 * * *`), thêm `workflow_dispatch` để chạy tay, và theo dõi "lần chạy gần nhất".

**Commit bằng `GITHUB_TOKEN` không kích hoạt workflow khác.** Nếu workflow A đẩy commit và bạn muốn workflow B chạy sau đó, B sẽ không chạy; cách xử lý là nối các bước thành các job `needs:` trong cùng một workflow (đúng như `daily.yml` của dự án này).

**Kiểm soát chạy trùng và thời gian.** `concurrency` với `cancel-in-progress: false` xếp hàng thay vì chạy đè; `timeout-minutes` ở mỗi job tránh job treo ăn phút chạy.

**Triển khai.** Dùng `environment` (có thể kèm phê duyệt thủ công) cho job deploy; job build chạy trước và chỉ khi thành công thì deploy mới chạy; nếu build lỗi, bản deploy cũ vẫn phục vụ.

```mermaid
flowchart LR
  T[schedule / dispatch] --> C[crawl\ncontents: write]
  C --> B[build\ncontents: read]
  B -->|needs: build| D[deploy\npages: write, id-token: write]
  B -.thất bại.-> K[Giữ bản deploy cũ]
```

## Ví dụ chạy được

Thuần Python với PyYAML (`pip install pyyaml`): kiểm tra các workflow trong `.github/workflows/` theo bốn quy tắc ở trên. Đây là kết quả chạy **trên chính repo này** (2026-12-01):

```python
import re, sys
from pathlib import Path
import yaml


def audit(path):
    wf = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    findings = []
    if "permissions" not in wf:
        findings.append(
            "thiếu `permissions` ở cấp workflow (GITHUB_TOKEN sẽ lấy quyền mặc định của repo)"
        )
    for name, job in wf.get("jobs", {}).items():
        if "timeout-minutes" not in job:
            findings.append(f"job '{name}': thiếu timeout-minutes (mặc định rất dài)")
        for step in job.get("steps", []):
            uses = step.get("uses", "")
            if uses and not uses.startswith("./"):
                ref = uses.split("@", 1)[1] if "@" in uses else ""
                if not re.fullmatch(r"[0-9a-f]{40}", ref):
                    findings.append(
                        f"job '{name}': {uses} ghim theo tag/nhánh, chưa ghim SHA đầy đủ"
                    )
    triggers = wf.get(True, wf.get("on", {}))  # PyYAML đọc `on:` thành True
    if "schedule" in (triggers if isinstance(triggers, dict) else {}) and "concurrency" not in wf:
        findings.append("workflow theo lịch nhưng không có `concurrency`")
    return findings


for p in sorted(Path(sys.argv[1]).glob("*.yml")):
    result = audit(p)
    print(f"== {p.name}: {len(result)} phát hiện")
    for f in result:
        print("   -", f)
```

Chạy `python audit.py .github/workflows` ra:

```
== ci.yml: 4 phát hiện
   - job 'python': actions/checkout@v7 ghim theo tag/nhánh, chưa ghim SHA đầy đủ
   - job 'python': astral-sh/setup-uv@v10.4.0 ghim theo tag/nhánh, chưa ghim SHA đầy đủ
   - job 'site': actions/checkout@v7 ghim theo tag/nhánh, chưa ghim SHA đầy đủ
   - job 'site': actions/setup-node@v7 ghim theo tag/nhánh, chưa ghim SHA đầy đủ
== daily.yml: 6 phát hiện
   - job 'crawl': actions/checkout@v7 ghim theo tag/nhánh, chưa ghim SHA đầy đủ
   - job 'crawl': astral-sh/setup-uv@v10.4.0 ghim theo tag/nhánh, chưa ghim SHA đầy đủ
   - job 'build': actions/checkout@v7 ghim theo tag/nhánh, chưa ghim SHA đầy đủ
   - job 'build': actions/setup-node@v7 ghim theo tag/nhánh, chưa ghim SHA đầy đủ
   - job 'build': actions/upload-pages-artifact@v5 ghim theo tag/nhánh, chưa ghim SHA đầy đủ
   - job 'deploy': actions/deploy-pages@v5 ghim theo tag/nhánh, chưa ghim SHA đầy đủ
```

Đọc kết quả: các quy tắc về `permissions`, `timeout-minutes` và `concurrency` đều đạt; còn lại 10 chỗ ghim theo tag. Đây là một **quyết định đánh đổi**, không phải lỗi mặc nhiên: tài liệu cho phép ghim tag khi tin người tạo (ở đây là `actions/*` của GitHub và `astral-sh`), đổi lại dễ đọc và nhận bản vá. Nếu mô hình đe dọa của bạn cao hơn, ghim SHA và bật Dependabot cho `github-actions`.

## Trong production

- **Bí mật**: dùng secrets/OIDC của nền tảng, không in secret ra log, không đưa vào image; hạn chế secret cho môi trường cần.
- **Tách quyền theo job** và theo môi trường (`staging` tự động, `production` cần phê duyệt).
- **Chạy trên PR từ fork**: không đưa secret cho mã không tin cậy (dùng sự kiện an toàn).
- **Tái lập**: ghim phiên bản công cụ (lockfile), dùng cache có khóa theo lockfile.
- **Theo dõi**: cảnh báo khi workflow theo lịch ngừng chạy, thời gian chạy tăng bất thường.
- **Kiểm thử cục bộ**: giữ phần lớn logic trong script/`make` chạy được ngoài CI; workflow chỉ gọi.

## Lỗi hay gặp

1. **Để quyền mặc định rộng** cho mọi job.
2. **Action bên thứ ba ghim theo nhánh** (`@main`).
3. **Quên timeout**, job treo đốt phút chạy.
4. **Kỳ vọng commit của bot kích hoạt workflow khác.**
5. **Đặt cron đúng đầu giờ** rồi bị trễ/bỏ lượt.

## Câu hỏi phỏng vấn thường gặp

1. **Làm sao bảo vệ GITHUB_TOKEN và secrets trong CI?** Gợi ý: quyền tối thiểu theo job, ghim action, OIDC thay secret dài hạn, không cho PR từ fork truy cập secret.
2. **Thiết kế pipeline build rồi deploy sao cho lỗi build không làm hỏng production?** Gợi ý: job `needs`, deploy chỉ khi build qua, bản cũ vẫn phục vụ, [canary](/glossary/canary-deployment).
3. **Những bẫy của workflow theo lịch?** Gợi ý: trễ/bỏ khi tải cao, chỉ nhánh mặc định, tắt sau 60 ngày không hoạt động (repo public), UTC.
