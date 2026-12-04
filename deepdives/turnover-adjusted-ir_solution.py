"""Lời giải mẫu gói "IR sau chi phí giao dịch" (deepdives/turnover-adjusted-ir.md). Chạy CPU, chỉ cần numpy.

Mô phỏng một tín hiệu có dự báo thật, phai dần (bán rã vài ngày). Làm mượt tín hiệu bằng trung bình trượt mũ
với các mức khác nhau, đo IR năm hóa trước và sau chi phí giao dịch tỉ lệ với turnover. Kiểm bằng assert:
1. IR sau chi phí luôn thấp hơn IR trước chi phí (ở mọi mức làm mượt).
2. IR trước chi phí cao nhất khi KHÔNG làm mượt, nhưng IR sau chi phí cao nhất ở một mức làm mượt vừa phải:
   giảm turnover có thể làm tăng IR thực nhận.
Đây là dữ liệu GIẢ để minh họa cơ chế, không phải kết quả trên thị trường thật.
"""

import numpy as np


def simulate(seed=0, days=3000, assets=200, half_life=5.0, ic=0.04, cost=0.0010):
    rng = np.random.default_rng(seed)
    rho = 0.5 ** (1 / half_life)  # tín hiệu thật tự tương quan, phai một nửa sau `half_life` ngày
    signal = np.zeros((days, assets))
    signal[0] = rng.standard_normal(assets)
    for t in range(1, days):
        signal[t] = rho * signal[t - 1] + np.sqrt(1 - rho**2) * rng.standard_normal(assets)
    # lợi nhuận ngày mai = IC * tín hiệu hôm nay + nhiễu (đơn vị: độ lệch chuẩn 1% mỗi ngày)
    returns = np.zeros((days, assets))
    returns[1:] = 0.01 * (
        ic * signal[:-1] + np.sqrt(1 - ic**2) * rng.standard_normal((days - 1, assets))
    )

    out = {}
    for smooth in (0.0, 0.5, 0.7, 0.8, 0.9, 0.95):  # 0 = không làm mượt; càng gần 1 càng chậm
        s = np.zeros_like(signal)
        s[0] = signal[0]
        for t in range(1, days):
            s[t] = smooth * s[t - 1] + (1 - smooth) * signal[t]
        w = s - s.mean(axis=1, keepdims=True)
        w /= np.abs(w).sum(axis=1, keepdims=True)  # tổng |w| = 1 (đòn bẩy cố định)
        gross = (w[:-1] * returns[1:]).sum(axis=1)
        turnover = np.abs(np.diff(w, axis=0)).sum(axis=1)
        net = gross - cost * turnover  # chi phí tỉ lệ với giá trị giao dịch
        ir = lambda x: x.mean() / x.std(ddof=1) * np.sqrt(252)  # noqa: E731
        out[smooth] = (ir(gross), ir(net), turnover.mean())
    return out


def main() -> None:
    res = simulate()
    print("làm mượt  IR trước phí  IR sau phí  turnover/ngày")
    for smooth, (g, n, to) in res.items():
        print(f"  {smooth:4.2f}     {g:8.2f}    {n:8.2f}     {to:6.3f}")
    assert all(n < g for g, n, _ in res.values()), "chi phí luôn làm giảm IR"
    best_gross = max(res, key=lambda s: res[s][0])
    best_net = max(res, key=lambda s: res[s][1])
    assert best_gross == 0.0, "trước phí: tín hiệu nguyên bản tốt nhất"
    assert 0.0 < best_net < 0.95, "sau phí: mức làm mượt vừa phải tốt nhất"
    print(
        f"IR trước phí cao nhất khi làm mượt = {best_gross}; IR sau phí cao nhất khi làm mượt = {best_net}"
    )


if __name__ == "__main__":
    main()
