"""Lời giải mẫu gói "Linear attention và delta rule" (deepdives/linear-attention-delta-rule.md). Chạy CPU, chỉ cần numpy.

Ba điều được kiểm bằng assert:
1. Linear attention nhân quả: dạng song song (QK^T có mặt nạ) bằng dạng hồi quy (trạng thái S_t = S_{t-1} + k_t v_t^T).
2. Ghi đè: lưu hai giá trị khác nhau vào cùng một khóa. Linear attention cộng dồn (nhiễu), delta rule thay bằng giá trị mới.
3. Delta rule: dạng hồi quy bằng dạng theo khối (chunkwise) dùng ma trận (I - tri(diag(beta) K K^T))^{-1},
   viết lại bằng numpy theo hàm delta_rule_chunkwise trong fla-org/flash-linear-attention (fla/ops/delta_rule/naive.py).
"""

import numpy as np


def linear_attention_parallel(q, k, v):
    mask = np.tril(np.ones((len(q), len(q))))
    return ((q @ k.T) * mask) @ v


def linear_attention_recurrent(q, k, v):
    S = np.zeros((k.shape[1], v.shape[1]))
    out = np.zeros_like(v)
    for t in range(len(q)):
        S = S + np.outer(k[t], v[t])  # cộng thêm, không bao giờ xóa
        out[t] = q[t] @ S
    return out


def delta_rule_recurrent(q, k, v, beta):
    """S_t = S_{t-1} + k_t (beta_t (v_t - S_{t-1}^T k_t))^T ; o_t = q_t S_t (giống naive.py, không nhân d_k^-0.5)."""
    S = np.zeros((k.shape[1], v.shape[1]))
    out = np.zeros_like(v)
    for t in range(len(q)):
        u = beta[t] * (v[t] - S.T @ k[t])  # phần "mới" so với điều bộ nhớ đang nhớ về khóa k_t
        S = S + np.outer(k[t], u)
        out[t] = q[t] @ S
    return out


def delta_rule_chunkwise(q, k, v, beta, chunk=4):
    """Cùng kết quả nhưng xử lý từng khối song song bên trong; chỉ còn vòng lặp giữa các khối."""
    L, dk = k.shape
    dv = v.shape[1]
    assert L % chunk == 0
    v_b = v * beta[:, None]
    k_b = k * beta[:, None]
    S = np.zeros((dk, dv))
    out = np.zeros_like(v)
    for s in range(0, L, chunk):
        qi, ki, vi, kbi = q[s : s + chunk], k[s : s + chunk], v_b[s : s + chunk], k_b[s : s + chunk]
        # T = (I + tril(diag(beta) K K^T, -1))^{-1}: gom các cập nhật delta trong khối thành một phép nhân ma trận
        A = np.tril(kbi @ ki.T, k=-1)
        T = np.linalg.inv(np.eye(chunk) + A)
        u = T @ vi  # giá trị "mới" của khối nếu bộ nhớ đầu khối rỗng
        w = T @ kbi
        u = u - w @ S  # trừ phần bộ nhớ đầu khối đã nhớ
        attn = np.tril(qi @ ki.T)
        out[s : s + chunk] = qi @ S + attn @ u
        S = S + ki.T @ u
    return out


def main() -> None:
    rng = np.random.default_rng(0)
    L, dk, dv = 16, 8, 4
    q, k, v = rng.normal(size=(L, dk)), rng.normal(size=(L, dk)), rng.normal(size=(L, dv))

    a, b = linear_attention_parallel(q, k, v), linear_attention_recurrent(q, k, v)
    assert np.allclose(a, b)
    print(f"1. linear attention: song song = hồi quy (sai khác lớn nhất {np.abs(a - b).max():.1e})")

    key = rng.normal(size=dk)
    key /= np.linalg.norm(key)  # khóa chuẩn hóa: delta rule với beta=1 ghi đè chính xác
    v1, v2 = np.array([1.0, 0, 0, 0]), np.array([0, 1.0, 0, 0])
    K, V = np.stack([key, key]), np.stack([v1, v2])
    lin = linear_attention_recurrent(K, K, V)[-1]
    delta = delta_rule_recurrent(K, K, V, np.ones(2))[-1]
    assert np.allclose(lin, v1 + v2) and np.allclose(delta, v2)
    print(
        f"2. ghi hai giá trị vào cùng một khóa rồi đọc lại: linear attention = {lin.round(3)}, delta rule = {delta.round(3)}"
    )

    kn = k / np.linalg.norm(k, axis=1, keepdims=True)
    beta = rng.uniform(0.1, 0.9, size=L)
    r, c = delta_rule_recurrent(q, kn, v, beta), delta_rule_chunkwise(q, kn, v, beta, chunk=4)
    assert np.allclose(r, c)
    print(
        f"3. delta rule: hồi quy = theo khối 4 bước (sai khác lớn nhất {np.abs(r - c).max():.1e})"
    )


if __name__ == "__main__":
    main()
