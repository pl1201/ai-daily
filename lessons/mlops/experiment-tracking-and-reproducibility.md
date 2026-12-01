---
title: "Theo dõi thí nghiệm và tái lập: ghi đủ để chạy lại được"
track: mlops
order: 1
level: intermediate
prerequisites: []
est_minutes: 8
tags: [mlops, experiment-tracking, reproducibility, mlflow, dvc, versioning]
sources:
  - title: "MLflow Tracking documentation"
    url: "https://mlflow.org/docs/latest/ml/tracking/"
    kind: official
    note: "Ghi tham số, metric, artifact của mỗi lần chạy; so sánh các lần chạy."
  - title: "DVC documentation"
    url: "https://dvc.org/doc"
    kind: official
    note: "Phiên bản hóa dữ liệu và pipeline bên cạnh git."
quiz:
  - q: "Để chạy lại một thí nghiệm và nhận cùng kết quả, tối thiểu cần ghi những gì?"
    options:
      - "Chỉ metric cuối cùng"
      - "Mã (commit), dữ liệu (phiên bản hoặc hash), tham số, seed ngẫu nhiên và môi trường (phiên bản thư viện/phần cứng)"
      - "Chỉ tên mô hình"
      - "Chỉ ảnh chụp màn hình biểu đồ"
    answer: 1
    explain: "Kết quả là hàm của mã, dữ liệu, tham số, seed và môi trường. Thiếu bất kỳ cái nào, bạn không thể tách nguyên nhân khi con số đổi."
  - q: "Hai lần chạy cùng tham số và cùng seed cho kết quả khác nhau. Việc đầu tiên nên kiểm tra là gì?"
    options:
      - "Đổi optimizer"
      - "Có yếu tố không xác định nào không được cố định: seed ở mọi thư viện, thứ tự dữ liệu, kernel không xác định trên GPU, phiên bản thư viện"
      - "Tăng batch size"
      - "Chạy lại cho đến khi giống"
    answer: 1
    explain: "Tái lập hoàn toàn cần cố định mọi nguồn ngẫu nhiên và biết nguồn không xác định (kernel GPU, đa luồng). Nếu không cố định được, hãy báo phương sai qua nhiều seed thay vì một con số."
  - q: "Vì sao nên băm (hash) tệp dữ liệu và ghi vào bản ghi thí nghiệm thay vì chỉ ghi đường dẫn?"
    options:
      - "Để tiết kiệm dung lượng"
      - "Vì đường dẫn không đổi nhưng nội dung tệp có thể đổi; hash cho biết đúng phiên bản dữ liệu đã dùng"
      - "Vì hash làm mô hình nhanh hơn"
      - "Vì bắt buộc bởi git"
    answer: 1
    explain: "Một đường dẫn như data/train.csv có thể bị ghi đè. Hash nội dung (hoặc phiên bản của công cụ như DVC) gắn kết quả với đúng dữ liệu."
status: draft
last_verified: null
---

## Vì sao cần biết

Sau ba tuần thử nghiệm, bạn có 40 lần chạy và không ai (kể cả bạn) nhớ lần nào dùng tham số nào, dữ liệu nào, mã nào. Con số "tốt nhất" không tái lập được thì vô giá trị. Theo dõi thí nghiệm là kỷ luật rẻ nhất để biến thử nghiệm lộn xộn thành bằng chứng so sánh được, và là nền móng của mọi thứ trong MLOps phía sau ([registry](/glossary/model-registry), triển khai, giám sát).

## Trực giác

Thí nghiệm khoa học có sổ ghi chép: thí nghiệm gì, dụng cụ nào, điều kiện nào, kết quả ra sao, để người khác (và bạn sau này) làm lại được. Theo dõi thí nghiệm là cuốn sổ đó, tự động.

## Cơ chế chi tiết

Kết quả của một lần chạy là hàm của năm thứ; thiếu thứ nào là mất khả năng tái lập:

| Thành phần | Ghi gì | Công cụ thường dùng |
| --- | --- | --- |
| Mã | git commit (và trạng thái "dirty") | git |
| Dữ liệu | phiên bản hoặc hash nội dung | DVC, hash tệp, phiên bản bảng |
| Tham số | siêu tham số, cấu hình | tệp cấu hình + công cụ tracking |
| Ngẫu nhiên | seed của mọi thư viện, thứ tự dữ liệu | cố định seed, ghi lại |
| Môi trường | phiên bản Python/thư viện, CUDA, phần cứng | lockfile, container |

Công cụ như MLflow Tracking lưu tham số, metric, artifact cho từng lần chạy và cho phép so sánh; DVC phiên bản hóa dữ liệu và pipeline cạnh git. Công cụ nào cũng chỉ ghi những gì bạn bảo nó ghi, nên vấn đề là **nguyên tắc**, không phải công cụ.

```mermaid
flowchart LR
  C[Mã: git commit] --> R[Một lần chạy]
  D[Dữ liệu: hash/phiên bản] --> R
  P[Tham số + seed] --> R
  E[Môi trường: lockfile/container] --> R
  R --> M[Metric + artifact]
  R --> L[(Bản ghi lần chạy:\nID = hash của đầu vào)]
  M --> L
```

**Ngẫu nhiên không xác định.** Ngay cả với seed cố định, một số phép toán GPU hoặc đa luồng cho kết quả khác nhau giữa các lần chạy. Cách trung thực: chạy nhiều seed và báo trung bình cùng độ lệch (xem bài khoảng tin cậy), thay vì một con số may mắn.

## Ví dụ chạy được

Thuần Python (CPU). Hàm `run_experiment` ghi tham số, seed, commit git, hash dữ liệu, phiên bản Python và kết quả vào một tệp JSON; mã định danh lần chạy là hash của đầu vào nên hai lần chạy giống nhau cho cùng ID:

```python
import hashlib, json, platform, random, subprocess
from pathlib import Path


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]


def git_commit():
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
    except Exception:
        return "không-có-git"


def train(params, seed):
    """Huấn luyện giả: 'mô hình' học một đường thẳng bằng gradient descent trên dữ liệu có nhiễu."""
    rng = random.Random(seed)
    xs = [i / 50 for i in range(50)]
    ys = [3 * x + 1 + rng.gauss(0, 0.1) for x in xs]
    w, b = 0.0, 0.0
    for _ in range(params["epochs"]):
        gw = sum(2 * (w * x + b - y) * x for x, y in zip(xs, ys)) / len(xs)
        gb = sum(2 * (w * x + b - y) for x, y in zip(xs, ys)) / len(xs)
        w, b = w - params["lr"] * gw, b - params["lr"] * gb
    mse = sum((w * x + b - y) ** 2 for x, y in zip(xs, ys)) / len(xs)
    return {"w": round(w, 4), "b": round(b, 4), "mse": round(mse, 5)}


def run_experiment(params, seed, data_file, out_dir):
    metrics = train(params, seed)
    record = {
        "params": params,
        "seed": seed,
        "git": git_commit(),
        "data_hash": file_hash(data_file),
        "python": platform.python_version(),
        "metrics": metrics,
    }
    key = {k: record[k] for k in ("params", "seed", "data_hash")}
    run_id = hashlib.sha256(json.dumps(key, sort_keys=True).encode()).hexdigest()[:8]
    Path(out_dir).mkdir(exist_ok=True)
    (Path(out_dir) / f"{run_id}.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    return run_id, metrics


data = Path("data.csv")
data.write_text("x,y\n1,2\n", encoding="utf-8")
a_id, a = run_experiment({"lr": 0.1, "epochs": 200}, seed=7, data_file=data, out_dir="runs")
b_id, b = run_experiment({"lr": 0.1, "epochs": 200}, seed=7, data_file=data, out_dir="runs")
c_id, c = run_experiment({"lr": 0.05, "epochs": 200}, seed=7, data_file=data, out_dir="runs")
print(f"lần 1: {a_id} {a}")
print(f"lần 2: {b_id} {b}  | tái lập được: {a == b and a_id == b_id}")
print(f"đổi lr: {c_id} {c}")
```

Kết quả khi chạy (2026-12-01):

```
lần 1: 8cc3de04 {'w': 2.8359, 'b': 1.0768, 'mse': 0.00839}
lần 2: 8cc3de04 {'w': 2.8359, 'b': 1.0768, 'mse': 0.00839}  | tái lập được: True
đổi lr: 7ae3cbd4 {'w': 2.4624, 'b': 1.2727, 'mse': 0.02856}
```

Đây là mô hình giả (hồi quy tuyến tính trên dữ liệu tổng hợp) chỉ để minh họa bản ghi; công cụ thật như MLflow làm việc này cùng giao diện so sánh. Lưu ý: tạo thư mục `runs` và `data.csv` ngay trong thư mục hiện hành khi chạy.

## Trong production

- **Mỗi lần chạy có ID**, liên kết được từ kết quả ngược về mã, dữ liệu, tham số. Không có ID thì không có kiểm toán.
- **Cấm "chạy tay không ghi"**: huấn luyện chỉ qua một lối vào ghi mọi thứ.
- **Phiên bản dữ liệu**: đừng ghi đè tập dữ liệu; thêm phiên bản mới.
- **Môi trường đóng băng**: lockfile hoặc image container, ghi hash image.
- **Lưu artifact quan trọng** (mô hình, tokenizer, cấu hình đánh giá) cùng lần chạy; xóa phần còn lại theo chính sách lưu giữ.
- **Báo kết quả với phương sai**: nhiều seed, khoảng tin cậy.

## Lỗi hay gặp

1. **Chỉ ghi metric tốt nhất**, mất bối cảnh các lần thất bại, nên không học được.
2. **Đường dẫn dữ liệu thay vì hash**, dữ liệu bị đổi âm thầm.
3. **Commit "dirty"** (mã chưa commit) nên không khôi phục được mã.
4. **Seed chỉ đặt cho một thư viện**, quên NumPy/PyTorch/DataLoader worker.
5. **So sánh các lần chạy có môi trường khác nhau** mà không biết.

## Câu hỏi phỏng vấn thường gặp

1. **Làm sao bảo đảm một thí nghiệm tái lập được?** Gợi ý: cố định và ghi mã, dữ liệu, tham số, seed, môi trường; nhận biết nguồn không xác định; báo phương sai.
2. **MLflow/DVC giải quyết phần nào?** Gợi ý: tracking tham số/metric/artifact; phiên bản hóa dữ liệu và pipeline; không thay cho kỷ luật.
3. **Hai lần chạy cùng seed khác kết quả: nguyên nhân?** Gợi ý: kernel GPU không xác định, thứ tự dữ liệu, đa luồng, phiên bản thư viện, seed thiếu.
