"""Sinh icon PWA bằng thư viện chuẩn (không cần Pillow): `python scripts/make_icons.py`.

Hình: nền xanh, quyển sách mở màu trắng. Siêu lấy mẫu 3x để mép mịn. Kết quả ghi vào site/public/icons/.
"""

import struct
import sys
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "public" / "icons"
BG = (11, 92, 173)  # #0b5cad
FG = (255, 255, 255)
ACCENT = (255, 196, 61)  # vạch đánh dấu trang


def inside_round_rect(x, y, x0, y0, x1, y1, r):
    if not (x0 <= x <= x1 and y0 <= y <= y1):
        return False
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y1 - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def pixel(u, v, maskable):
    """u, v trong [0,1]. Trả màu RGB."""
    scale = 0.62 if maskable else 0.78  # maskable: giữ nội dung trong vùng an toàn (80% ở giữa)
    gx, gy = (u - 0.5) / scale + 0.5, (v - 0.5) / scale + 0.5
    # hai trang sách, hơi nghiêng vào giữa bằng cách dịch theo chiều cao
    left = inside_round_rect(gx, gy, 0.14, 0.26, 0.48, 0.76, 0.04)
    right = inside_round_rect(gx, gy, 0.52, 0.26, 0.86, 0.76, 0.04)
    mark = inside_round_rect(gx, gy, 0.60, 0.26, 0.68, 0.50, 0.01)
    if mark:
        return ACCENT
    if left or right:
        return FG
    return BG


def render(size, maskable=False, rounded=True):
    ss = 3
    rows = []
    for py in range(size):
        row = bytearray()
        for px in range(size):
            r = g = b = 0
            for sy in range(ss):
                for sx in range(ss):
                    u, v = (px + (sx + 0.5) / ss) / size, (py + (sy + 0.5) / ss) / size
                    if rounded and not maskable and not inside_round_rect(u, v, 0, 0, 1, 1, 0.18):
                        c = None
                    else:
                        c = pixel(u, v, maskable)
                    if c is None:
                        continue
                    r, g, b = r + c[0], g + c[1], b + c[2]
            n = ss * ss
            covered = sum(
                1
                for sy in range(ss)
                for sx in range(ss)
                if not (
                    rounded
                    and not maskable
                    and not inside_round_rect(
                        (px + (sx + 0.5) / ss) / size,
                        (py + (sy + 0.5) / ss) / size,
                        0,
                        0,
                        1,
                        1,
                        0.18,
                    )
                )
            )
            if covered == 0:
                row += bytes((0, 0, 0, 0))
            else:
                row += bytes((r // covered, g // covered, b // covered, 255 * covered // n))
        rows.append(bytes(row))
    return rows


def png_bytes(rows, size):
    raw = b"".join(b"\x00" + r for r in rows)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, size, maskable in (
        ("icon-192.png", 192, False),
        ("icon-512.png", 512, False),
        ("icon-maskable-512.png", 512, True),
        ("apple-touch-icon.png", 180, True),
    ):
        (OUT / name).write_bytes(png_bytes(render(size, maskable), size))
        print("wrote", OUT / name)
    (OUT.parent / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#0b5cad"/>'
        '<rect x="9" y="17" width="22" height="32" rx="2.5" fill="#fff"/><rect x="33" y="17" width="22" height="32" rx="2.5" fill="#fff"/>'
        '<rect x="38" y="17" width="5" height="15" rx="0.6" fill="#ffc43d"/></svg>\n',
        encoding="utf-8",
    )
    print("wrote favicon.svg")


if __name__ == "__main__":
    sys.exit(main())
