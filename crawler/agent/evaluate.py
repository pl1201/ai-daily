"""Đánh giá agent trên 20 mục mẫu do bạn chấm tay (SPEC mục 8.1): `make agent-eval`.

Quy trình
  1. `prepare`: chọn 20 mục từ dữ liệu ngày mới nhất -> agent_eval/items.json (chạy một lần, rồi giữ cố định).
  2. `run`: gọi agent hiện cấu hình (AGENT_PROVIDER, OLLAMA_MODEL) trên 20 mục -> agent_eval/outputs/<tên>.json
     và tạo sẵn agent_eval/labels/<tên>.json để BẠN điền true/false cho từng mục:
       dung_y (đúng ý), khong_bia (không bịa), co_ich (có ích).
  3. `score`: in tỉ lệ đạt (mục có cả ba nhãn true / số mục đã chấm) kèm các kiểm tra tự động.
Chạy lại `run` + `score` mỗi khi đổi prompt (PROMPT_VERSION) hoặc đổi model.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from crawler.agent import editor
from crawler.agent.providers import ProviderError, make_provider
from crawler.lessons import LintError, load_all
from crawler.models import DailyData, Item
from crawler.util import setup_console

ROOT = Path(__file__).resolve().parent.parent.parent
EVAL_DIR = ROOT / "agent_eval"
LABELS = ("dung_y", "khong_bia", "co_ich")
N_ITEMS = 20


def _safe(name: str) -> str:
    return re.sub(r"[^\w.\-]+", "_", name)


def prepare(data_dir: Path, out: Path = EVAL_DIR / "items.json", n: int = N_ITEMS) -> int:
    index = json.loads((data_dir / "index.json").read_text(encoding="utf-8"))
    day = DailyData.model_validate_json(
        (data_dir / f"{index['latest']}.json").read_text(encoding="utf-8")
    )
    sections = [
        day.sections.dev_news,
        day.sections.ai_news,
        day.sections.repos,
        day.sections.papers,
    ]
    chosen: list[Item] = []
    rank = 0
    while len(chosen) < n and any(rank < len(s) for s in sections):
        chosen += [s[rank] for s in sections if rank < len(s) and len(chosen) + 0 < n]
        rank += 1
    chosen = chosen[:n]
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = [
        i.model_dump(
            mode="json",
            include={
                "id",
                "title",
                "url",
                "source",
                "category",
                "summary",
                "metrics",
                "tags",
                "published_at",
            },
        )
        for i in chosen
    ]
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Đã ghi {len(chosen)} mục vào {out}")
    return 0 if len(chosen) == n else 1


def load_items(path: Path = EVAL_DIR / "items.json") -> list[Item]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    return [Item.model_validate({"score": 0, **r}) for r in rows]


def run_eval(items_path: Path = EVAL_DIR / "items.json", provider=None) -> Path | None:
    provider = provider or make_provider()
    if provider.name == "none":
        print(
            "AGENT_PROVIDER=none: đặt AGENT_PROVIDER=ollama và OLLAMA_MODEL để chạy đánh giá.",
            file=sys.stderr,
        )
        return None
    items = load_items(items_path)
    try:
        lessons_all, terms_all = load_all()
    except LintError:
        lessons_all, terms_all = [], []
    lessons = {lsn.slug: lsn.meta.title for lsn in lessons_all}
    terms = {t.slug: t.meta.term for t in terms_all}
    result = editor.edit_items(items, provider, lessons, terms, max_items=len(items))

    name = _safe(f"{provider.name}-{provider.model or 'default'}-{editor.PROMPT_VERSION}")
    out = EVAL_DIR / "outputs" / f"{name}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    per_item = []
    for it in items:
        per_item.append(
            {
                "id": it.id,
                "title": it.title,
                "summary": it.summary,
                "why_read": (result.why_read.get(it.id) if result else None),
                "lessons": (result.lessons.get(it.id, []) if result else []),
                "terms": (result.terms.get(it.id, []) if result else []),
            }
        )
    record = {
        "provider": provider.name,
        "model": provider.model,
        "prompt_version": editor.PROMPT_VERSION,
        "output_usable": result is not None,
        "calls": result.calls if result else None,
        "headline": result.headline if result else None,
        "dropped": result.dropped if result else [],
        "items": per_item,
    }
    out.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    labels = EVAL_DIR / "labels" / f"{name}.json"
    if not labels.exists():
        labels.parent.mkdir(parents=True, exist_ok=True)
        template = {i["id"]: {k: None for k in LABELS} | {"ghi_chu": ""} for i in per_item}
        labels.write_text(
            json.dumps(template, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )
    print(f"Đã ghi {out}\nHãy điền nhãn true/false vào {labels} rồi chạy `make agent-eval-score`.")
    return out


def score(output_path: Path, labels_path: Path | None = None) -> dict:
    record = json.loads(output_path.read_text(encoding="utf-8"))
    labels_path = labels_path or EVAL_DIR / "labels" / output_path.name
    labels = json.loads(labels_path.read_text(encoding="utf-8")) if labels_path.exists() else {}
    items = record["items"]
    with_why = sum(1 for i in items if i["why_read"])
    graded = [
        i for i in items if all(isinstance(labels.get(i["id"], {}).get(k), bool) for k in LABELS)
    ]
    passed = [i for i in graded if all(labels[i["id"]][k] for k in LABELS)]
    per_label = {
        k: (sum(1 for i in graded if labels[i["id"]][k]) / len(graded) if graded else None)
        for k in LABELS
    }
    return {
        "model": record["model"],
        "prompt_version": record["prompt_version"],
        "output_usable": record["output_usable"],
        "coverage": f"{with_why}/{len(items)}",
        "dropped_by_guardrails": len(record["dropped"]),
        "graded": len(graded),
        "passed": len(passed),
        "pass_rate": (len(passed) / len(graded)) if graded else None,
        "per_label": per_label,
    }


def main(argv: list[str] | None = None) -> int:
    setup_console()
    parser = argparse.ArgumentParser(prog="agent-eval")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--data-dir", default=str(ROOT / "data"))
    sub.add_parser("run")
    s = sub.add_parser("score")
    s.add_argument("output", nargs="?")
    args = parser.parse_args(argv)

    if args.cmd == "prepare":
        return prepare(Path(args.data_dir))
    if args.cmd == "run":
        try:
            return 0 if run_eval() else 1
        except ProviderError as exc:
            print(f"Lỗi cấu hình provider: {exc}", file=sys.stderr)
            return 2
    outputs = [Path(args.output)] if args.output else sorted((EVAL_DIR / "outputs").glob("*.json"))
    if not outputs:
        print("Chưa có kết quả nào: chạy `make agent-eval` trước.", file=sys.stderr)
        return 1
    for path in outputs:
        r = score(path)
        rate = (
            "chưa chấm"
            if r["pass_rate"] is None
            else f"{r['passed']}/{r['graded']} = {r['pass_rate']:.0%}"
        )
        print(
            f"{path.name}: tỉ lệ đạt {rate} | phủ why_read {r['coverage']} | chốt chặn loại {r['dropped_by_guardrails']} phần"
        )
        if r["graded"]:
            print("   " + ", ".join(f"{k}={v:.0%}" for k, v in r["per_label"].items()))
        elif r["output_usable"]:
            print(
                f"   Điền nhãn vào agent_eval/labels/{path.name} (true/false cho {', '.join(LABELS)})."
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
