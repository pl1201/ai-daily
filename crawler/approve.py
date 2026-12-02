"""Duyệt nội dung nháp: `make approve ARGS="lesson:<track>/<tên> problem:<slug> alpha:<slug>"`.

CHỈ chủ dự án chạy lệnh này (CLAUDE.md: không ai khác được đánh dấu `reviewed`). Cần liệt kê từng mục, không có "tất cả".
Mỗi mục: đổi `status: draft` thành `status: reviewed` và đặt `last_verified` là hôm nay; sau đó lint lại toàn bộ,
nếu lỗi thì hoàn tác mọi file đã sửa. `--dry-run` chỉ in việc sẽ làm.
"""

from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

from crawler import alphas, lessons, quant_problems
from crawler.util import setup_console, utc_now, vn_date

ROOT = Path(__file__).resolve().parent.parent
KINDS = {
    "lesson": lambda root, name: root / "lessons" / f"{name}.md",
    "problem": lambda root, name: root / "quant" / "problems" / f"{name}.md",
    "alpha": lambda root, name: root / "quant" / "alphas" / f"{name}.md",
}
_STATUS = re.compile(r"^status:\s*draft\s*$", re.M)
_VERIFIED = re.compile(r"^last_verified:.*$", re.M)


class ApproveError(Exception):
    pass


def _front_end(text: str) -> int:
    m = re.match(r"\A---\r?\n.*?\r?\n---\r?\n", text, re.S)
    if not m:
        raise ApproveError("thiếu front-matter")
    return m.end()


def approve_text(text: str, today: date) -> str:
    """Trả văn bản đã duyệt. Chỉ sửa trong front-matter; ném ApproveError nếu không phải bản nháp."""
    end = _front_end(text)
    front, body = text[:end], text[end:]
    if not _STATUS.search(front):
        raise ApproveError("không phải bản nháp (không có dòng `status: draft`)")
    front = _STATUS.sub("status: reviewed", front, count=1)
    stamp = f"last_verified: {today.isoformat()}"
    if _VERIFIED.search(front):
        front = _VERIFIED.sub(stamp, front, count=1)
    else:
        front = re.sub(r"^(status: reviewed)$", rf"\1\n{stamp}", front, count=1, flags=re.M)
    return front + body


def resolve(root: Path, ref: str) -> Path:
    kind, _, name = ref.partition(":")
    if kind not in KINDS or not name or ".." in name:
        raise ApproveError(
            f"'{ref}': dạng đúng là lesson:<track>/<tên>, problem:<slug> hoặc alpha:<slug>"
        )
    path = KINDS[kind](root, name)
    if not path.exists():
        raise ApproveError(f"'{ref}': không có file {path.relative_to(root).as_posix()}")
    return path


def lint(root: Path) -> None:
    lessons.load_all(root / "lessons", root / "glossary")
    quant_problems.load_all(root / "quant" / "problems")
    alphas.load_all(root / "quant" / "alphas")


def approve(root: Path, refs: list[str], today: date, *, dry_run: bool = False) -> list[str]:
    if not refs:
        raise ApproveError("hãy liệt kê từng mục cần duyệt (không có chế độ duyệt tất cả)")
    if len(set(refs)) != len(refs):
        raise ApproveError("có mục bị liệt kê hai lần")
    original: dict[Path, str] = {}
    changed: list[str] = []
    for ref in refs:
        path = resolve(root, ref)
        text = path.read_text(encoding="utf-8")
        try:
            new = approve_text(text, today)
        except ApproveError as exc:
            raise ApproveError(f"'{ref}': {exc}") from exc
        original[path] = text
        changed.append(ref)
        if not dry_run:
            path.write_text(new, encoding="utf-8")
    if dry_run:
        return changed
    try:
        lint(root)
    except Exception as exc:
        for path, text in original.items():
            path.write_text(text, encoding="utf-8")
        raise ApproveError(f"lint lỗi sau khi duyệt, đã hoàn tác tất cả: {exc}") from exc
    return changed


def main(argv: list[str] | None = None) -> int:
    setup_console()
    args = sys.argv[1:] if argv is None else argv
    dry = "--dry-run" in args
    refs = [a for a in args if not a.startswith("--")]
    try:
        done = approve(ROOT, refs, vn_date(utc_now()), dry_run=dry)
    except ApproveError as exc:
        print(f"LỖI: {exc}", file=sys.stderr)
        return 1
    verb = "Sẽ duyệt" if dry else "Đã duyệt"
    print(f"{verb} {len(done)} mục:")
    for ref in done:
        print(f"  - {ref}")
    if not dry:
        print("Hãy xem `git diff`, rồi commit.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
