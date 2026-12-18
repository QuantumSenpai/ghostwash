import argparse
import json

from .pipeline import inspect_file, run
from .style import load_style


def main():
    p = argparse.ArgumentParser(prog="humanizer")
    p.add_argument("input")
    p.add_argument("-o", "--output")
    p.add_argument("--json", action="store_true")
    p.add_argument("--inspect", action="store_true", help="report signals without rewriting the input")
    p.add_argument("--ml", action="store_true")
    p.add_argument("--strength", choices=("light", "heavy"), default="light")
    p.add_argument("--style")
    p.add_argument("--scope", choices=("flagged", "all"), default="flagged")
    a = p.parse_args()
    if a.inspect:
        if a.output or a.ml or a.style:
            p.error("--inspect cannot be combined with --output, --ml, or --style")
        print(json.dumps(inspect_file(a.input), ensure_ascii=False, indent=2))
        return
    rewriter = None
    if a.ml:
        from .rewrite import make_rewriter

        rewriter = make_rewriter(a.strength, load_style(a.style), scope=a.scope)
    r = run(a.input, a.output, rewriter)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return
    print(f"saved: {r['out']}")
    print(f"invisible chars removed: {r['invisible_removed']}")
    print(f"style flags: {r['score_before']} -> {r['score_after']}")
    print(f"sections changed: {r['units_changed']}")


if __name__ == "__main__":
    main()
