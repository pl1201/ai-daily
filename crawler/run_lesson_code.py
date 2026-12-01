"""Chạy các khối ```python trong bài học và đối chiếu với khối "Kết quả khi chạy": `make lessons-run`.

Mỗi dòng in ra của mã phải xuất hiện trong khối kết quả của bài (so khớp nguyên dòng, bỏ khoảng trắng cuối).
Bài có số liệu phụ thuộc thời gian thật có thể lệch nhẹ; công cụ chỉ báo, người đọc quyết định.
Mã chạy trong thư mục tạm riêng; bài dùng numpy được chạy qua `uv run --with numpy`.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from crawler.lessons import LESSONS_DIR
from crawler.util import setup_console

PY_BLOCK = re.compile(r"```python\n(.*?)```", re.S)
RESULT_BLOCK = re.compile(r"Kết quả khi chạy[^\n]*\n\s*```[a-z]*\n(.*?)```", re.S)


def run_block(code: str, timeout: int = 280) -> subprocess.CompletedProcess:
    workdir = Path(tempfile.mkdtemp(prefix="lesson-run-"))
    script = workdir / "block.py"
    script.write_text(code, encoding="utf-8")
    env = {**os.environ, "PYTHONUTF8": "1"}
    if "numpy" in code:
        cmd = ["uv", "run", "--no-project", "--with", "numpy", "python", str(script)]
    else:
        cmd = [sys.executable, str(script)]
    return subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", env=env, timeout=timeout, cwd=workdir
    )


def check_lesson(path: Path) -> list[str]:
    """Trả danh sách vấn đề (rỗng nếu khớp hoặc bài không có khối kết quả)."""
    text = path.read_text(encoding="utf-8")
    blocks = PY_BLOCK.findall(text)
    results = RESULT_BLOCK.findall(text)
    if not blocks or not results:
        return []
    expected = {line.rstrip() for res in results for line in res.splitlines() if line.strip()}
    problems: list[str] = []
    for i, code in enumerate(blocks, 1):
        proc = run_block(code)
        if proc.returncode != 0:
            problems.append(f"khối {i}: lỗi thoát {proc.returncode}: {proc.stderr.strip()[-200:]}")
            continue
        for line in proc.stdout.splitlines():
            if line.strip() and line.rstrip() not in expected:
                problems.append(
                    f"khối {i}: dòng không có trong phần kết quả của bài: {line.rstrip()!r}"
                )
    return problems


def main(argv: list[str] | None = None) -> int:
    setup_console()
    paths = [Path(a) for a in (argv or sys.argv[1:])] or sorted(LESSONS_DIR.glob("*/*.md"))
    bad = 0
    for path in paths:
        problems = check_lesson(path)
        rel = f"{path.parent.name}/{path.stem}"
        print(("OK       " if not problems else "LỆCH     ") + rel)
        for p in problems:
            print("          -", p)
        bad += bool(problems)
    print(f"\n{len(paths) - bad}/{len(paths)} bài khớp kết quả đã ghi.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
