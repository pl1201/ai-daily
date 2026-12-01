---
title: "Kubernetes: requests, limits, QoS và xếp lịch GPU"
track: devops-sre
order: 2
level: intermediate
prerequisites: [devops-sre/docker-image-best-practices]
est_minutes: 9
tags: [kubernetes, resources, qos, gpu, scheduling, requests-limits]
sources:
  - title: "Kubernetes: Resource Management for Pods and Containers"
    url: "https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/"
    kind: official
  - title: "Kubernetes: Pod Quality of Service Classes"
    url: "https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/"
    kind: official
  - title: "Kubernetes: Schedule GPUs"
    url: "https://kubernetes.io/docs/tasks/manage-gpus/scheduling-gpus/"
    kind: official
    note: "Cách khai GPU, yêu cầu về plugin thiết bị và hạn chế của tài nguyên mở rộng."
quiz:
  - q: "Scheduler của Kubernetes dùng giá trị nào để quyết định pod vừa node hay không?"
    options:
      - "limits"
      - "requests"
      - "mức sử dụng thực tế hiện tại"
      - "tên namespace"
    answer: 1
    explain: "Scheduler dựa trên tổng requests của các pod so với tài nguyên khả dụng của node. Limits là mức trần do kernel cưỡng chế lúc chạy, không dùng để xếp lịch."
  - q: "Container vượt memory limit bị làm gì, còn vượt cpu limit thì sao?"
    options:
      - "Cả hai đều bị kill"
      - "Vượt memory limit có thể bị kernel kill (OOM); cpu limit được cưỡng chế bằng cách bóp (throttle), không kill"
      - "Cả hai đều bị bóp"
      - "Không có gì xảy ra"
    answer: 1
    explain: "Tài liệu: giới hạn CPU được cưỡng chế bằng throttling; giới hạn bộ nhớ được cưỡng chế bằng OOM kill khi kernel phát hiện áp lực bộ nhớ."
  - q: "Cách khai báo GPU đúng cho một container là gì?"
    options:
      - "Chỉ khai trong requests"
      - "Khai trong limits (requests nếu có phải bằng limits); không khai requests mà thiếu limits"
      - "Khai trong labels"
      - "Không cần khai, tự động có GPU"
    answer: 1
    explain: "Theo tài liệu GPU: GPU chỉ nên khai ở limits; có thể chỉ khai limits (dùng làm request), hoặc khai cả hai nhưng phải bằng nhau; khai requests mà không có limits là lỗi."
status: draft
last_verified: null
---

## Vì sao cần biết

Phần lớn sự cố khó hiểu của dịch vụ ML trên Kubernetes xuất phát từ hai dòng cấu hình: pod bị `OOMKilled` vì giới hạn bộ nhớ quá thấp so với [KV cache](/glossary/kv-cache)/ảnh tải vào, pod không bao giờ được xếp lịch vì yêu cầu GPU sai, hoặc dịch vụ chậm bất thường do CPU bị bóp. Hiểu `requests`, `limits` và lớp [QoS](/glossary/qos-class) giúp bạn chọn số hợp lý và đoán đúng pod nào bị đuổi trước khi node cạn tài nguyên.

## Trực giác

`requests` giống đặt chỗ nhà hàng: bàn dành riêng cho bạn, nhà hàng (scheduler) chỉ nhận thêm khách khi còn bàn. `limits` giống quy định "mỗi nhóm ăn tối đa X": ăn vượt CPU thì bị phục vụ chậm lại (throttle), ăn vượt bộ nhớ thì bị mời ra (OOM kill). Khi nhà hàng hết chỗ, khách không đặt bàn bị mời ra trước.

## Cơ chế chi tiết

**Requests** quyết định xếp lịch: tổng requests của pod trên node không vượt tài nguyên cấp phát của node. **Limits** do kernel cưỡng chế: giới hạn CPU bằng throttling; giới hạn bộ nhớ bằng OOM kill khi có áp lực bộ nhớ.

**Lớp QoS** suy ra từ cấu hình (không đặt tay), quyết định thứ tự bị đuổi khi node thiếu tài nguyên: **BestEffort** trước, rồi **Burstable**, cuối cùng **Guaranteed**.

| Lớp | Điều kiện | Ý nghĩa |
| --- | --- | --- |
| Guaranteed | mọi container có requests = limits cho cả CPU và bộ nhớ | ít bị đuổi nhất, hiệu năng dễ đoán |
| Burstable | có requests/limits nhưng không thỏa Guaranteed | giữa hai đầu |
| BestEffort | không khai gì | bị đuổi đầu tiên |

**GPU** là *extended resource* do device plugin cung cấp (ví dụ `nvidia.com/gpu`). Theo tài liệu: GPU chỉ nên khai ở `limits`; có thể chỉ khai limits (Kubernetes dùng làm requests), hoặc khai cả hai nhưng phải **bằng nhau**; không thể khai requests mà thiếu limits. Không chia nhỏ một GPU giữa các container theo cách này (chia sẻ GPU cần cơ chế bổ sung như MIG hoặc time-slicing do nhà cung cấp hỗ trợ; xem tài liệu của họ).

**Đặc thù ML**: dịch vụ suy luận cần bộ nhớ host đủ cho tải mô hình, bộ đệm tokenizer và batch; đặt `limits` bộ nhớ sát `requests` để có hành vi dự đoán được; dùng Guaranteed cho dịch vụ nhạy độ trễ.

```mermaid
flowchart TD
  P[Pod mới] --> S{Scheduler:\nΣ requests ≤ còn trống trên node?}
  S -->|không| PEND[Pending]
  S -->|có| N[Gán vào node]
  N --> RUN[Chạy: kernel cưỡng chế limits]
  RUN -->|vượt CPU limit| TH[Throttle]
  RUN -->|vượt memory limit| OOM[OOMKilled]
  RUN -->|node thiếu tài nguyên| EV[Đuổi theo QoS:\nBestEffort → Burstable → Guaranteed]
```

## Ví dụ chạy được

Thuần Python (CPU): phân loại QoS theo quy tắc trên, kiểm tra khai báo GPU và mô phỏng việc xếp lịch vào một node 4 CPU, 16 GiB, 1 GPU. Đây là mô hình đơn giản hóa để nắm quy tắc, không thay `kubectl`:

```python
def qos_class(pod):
    containers = pod["containers"]
    any_set, all_guaranteed = False, True
    for c in containers:
        req, lim = c.get("requests", {}), c.get("limits", {})
        if req or lim:
            any_set = True
        for res in ("cpu", "memory"):
            if res not in lim or req.get(res, lim[res]) != lim[res]:
                all_guaranteed = False
    if not any_set:
        return "BestEffort"
    return "Guaranteed" if all_guaranteed else "Burstable"


def effective_gpu(container):
    req, lim = container.get("requests", {}), container.get("limits", {})
    if "nvidia.com/gpu" in req and "nvidia.com/gpu" not in lim:
        raise ValueError("khai GPU ở requests mà thiếu limits")
    if "nvidia.com/gpu" in req and req["nvidia.com/gpu"] != lim["nvidia.com/gpu"]:
        raise ValueError("requests và limits của GPU phải bằng nhau")
    return lim.get("nvidia.com/gpu", 0)


def cpu_m(v):
    return int(v[:-1]) if v.endswith("m") else int(float(v) * 1000)


def mem_mi(v):
    return int(v[:-2]) if v.endswith("Mi") else int(float(v[:-2]) * 1024)


def schedulable(pod, node_free):
    need_cpu = sum(
        cpu_m(c.get("requests", c.get("limits", {})).get("cpu", "0")) for c in pod["containers"]
    )
    need_mem = sum(
        mem_mi(c.get("requests", c.get("limits", {})).get("memory", "0Mi"))
        for c in pod["containers"]
    )
    need_gpu = sum(effective_gpu(c) for c in pod["containers"])
    ok = (
        need_cpu <= node_free["cpu_m"]
        and need_mem <= node_free["mem_mi"]
        and need_gpu <= node_free["gpu"]
    )
    return ok, (need_cpu, need_mem, need_gpu)


pods = {
    "api (request=limit)": {
        "containers": [
            {
                "requests": {"cpu": "500m", "memory": "512Mi"},
                "limits": {"cpu": "500m", "memory": "512Mi"},
            }
        ]
    },
    "worker (chỉ request)": {"containers": [{"requests": {"cpu": "250m", "memory": "256Mi"}}]},
    "batch (không khai gì)": {"containers": [{}]},
    "suy luận GPU": {
        "containers": [
            {
                "requests": {"cpu": "2", "memory": "8192Mi"},
                "limits": {"cpu": "2", "memory": "8192Mi", "nvidia.com/gpu": 1},
            }
        ]
    },
}
node = {"cpu_m": 4000, "mem_mi": 16384, "gpu": 1}
for name, pod in pods.items():
    ok, need = schedulable(pod, node)
    print(
        f"{name:<22} QoS={qos_class(pod):<11} cần cpu={need[0]}m mem={need[1]}Mi gpu={need[2]} -> {'xếp được' if ok else 'không vừa'}"
    )
try:
    effective_gpu({"requests": {"nvidia.com/gpu": 1}})
except ValueError as e:
    print("lỗi cấu hình GPU:", e)
```

Kết quả khi chạy (2026-12-01):

```
api (request=limit)    QoS=Guaranteed  cần cpu=500m mem=512Mi gpu=0 -> xếp được
worker (chỉ request)   QoS=Burstable   cần cpu=250m mem=256Mi gpu=0 -> xếp được
batch (không khai gì)  QoS=BestEffort  cần cpu=0m mem=0Mi gpu=0 -> xếp được
suy luận GPU           QoS=Guaranteed  cần cpu=2000m mem=8192Mi gpu=1 -> xếp được
lỗi cấu hình GPU: khai GPU ở requests mà thiếu limits
```

Ghi chú trung thực: máy tác giả có `kubectl` nhưng không có cluster nên chưa kiểm chứng trên cluster thật; hãy đối chiếu hành vi bằng `kubectl describe pod` (xem `QoS Class`) và `kubectl describe node` (xem phần `Allocated resources`).

## Trong production

- **Đo trước khi đặt**: chạy thử dưới tải thật, đo bộ nhớ đỉnh và CPU; đặt `requests` theo mức dùng thường xuyên, `limits` bộ nhớ có đệm hợp lý.
- **Dịch vụ suy luận GPU**: nên Guaranteed; kiểm tra `nvidia.com/gpu` có trên node (device plugin đã cài) và dùng `nodeSelector`/taint-toleration để tách node GPU khỏi tải thường.
- **Bộ nhớ**: OOMKilled thường do đỉnh tải (batch lớn, ngữ cảnh dài) vượt giới hạn; đặt giới hạn theo đỉnh, không theo trung bình.
- **CPU limit có thể gây độ trễ đuôi** do throttle; nhiều đội để requests rõ ràng và cân nhắc không đặt CPU limit cho dịch vụ nhạy độ trễ (đánh đổi, tùy chính sách cụm).
- **Tự động mở rộng** (HPA) dựa trên chỉ số phù hợp (độ dài hàng đợi, tỉ lệ sử dụng), không chỉ CPU.
- **Quota theo namespace** để một nhóm không chiếm hết GPU.

## Lỗi hay gặp

1. **Không khai requests/limits**, pod thành BestEffort và bị đuổi đầu tiên.
2. **limits bộ nhớ thấp hơn đỉnh thực tế** nên OOMKilled lặp lại.
3. **Khai GPU ở requests** mà thiếu limits (bị từ chối).
4. **Quên toleration/selector**, pod GPU không bao giờ được xếp lịch (Pending).
5. **Đặt requests quá lớn** "cho chắc", node đầy mà thực tế rảnh.

## Câu hỏi phỏng vấn thường gặp

1. **Requests và limits khác nhau thế nào?** Gợi ý: requests cho xếp lịch, limits cưỡng chế lúc chạy; CPU throttle, bộ nhớ OOM kill.
2. **QoS class là gì và ảnh hưởng gì?** Gợi ý: Guaranteed/Burstable/BestEffort suy ra từ cấu hình; thứ tự bị đuổi khi node thiếu tài nguyên.
3. **Xếp lịch pod dùng GPU ra sao?** Gợi ý: device plugin, extended resource `nvidia.com/gpu` ở limits, taint/selector, không chia nhỏ GPU nếu không có cơ chế riêng.
