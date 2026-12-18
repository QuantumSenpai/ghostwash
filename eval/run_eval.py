import argparse
import json
import time
from pathlib import Path

from core.ml.loader import get_llm
from core.pipeline import run
from core.rewrite import make_rewriter
from core.style import load_style


def main():
    p = argparse.ArgumentParser()
    p.add_argument("files", nargs="+")
    p.add_argument("--strength", choices=("light", "heavy"), default="light")
    p.add_argument("--style")
    p.add_argument("--out", default="/tmp/ghostwash_eval")
    p.add_argument("--rules-only", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--scope", choices=("flagged", "all"), default="flagged")
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t = time.perf_counter()
    rewriter, model_load = None, None
    if not a.rules_only:
        llm = get_llm()
        model_load = time.perf_counter() - t
        rewriter = make_rewriter(a.strength, load_style(a.style), llm=llm, scope=a.scope)
    rows = []
    for index, f in enumerate(map(Path, a.files), start=1):
        case = out / str(index)
        case.mkdir(exist_ok=True)
        row = {"input": str(f), "variants": {}}
        rows.append(row)
        try:
            for name, rewrite in (("rules", None), ("ml", rewriter)):
                if name == "ml" and rewrite is None:
                    continue
                start = time.perf_counter()
                result = run(f, case / f"{name}.{f.name}", rewrite)
                row["variants"][name] = {
                    "out": result["out"],
                    "before": result["analysis"]["before"],
                    "after": result["analysis"]["after"],
                    "invisible_removed": result["invisible_removed"],
                    "units_changed": result["units_changed"],
                    "seconds": round(time.perf_counter() - start, 4),
                }
        except Exception as e:
            row["error"] = f"{type(e).__name__}: {e}"
    report = {"strength": a.strength, "scope": a.scope, "model_load_seconds": model_load, "cases": rows}
    if a.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Outputs in {out}\n")
        print("| File | Mode | Style before | Style after | Sections changed | Seconds |")
        print("|---|---|---|---|---|---|")
        for row in rows:
            for mode, result in row["variants"].items():
                print(
                    f"| {row['input']} | {mode} | {result['before']['style_score']} | "
                    f"{result['after']['style_score']} | {result['units_changed']} | {result['seconds']} |"
                )
        for row in rows:
            if "error" in row:
                print(f"{row['input']}: {row['error']}")
    return int(any("error" in row for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
