"""Part 2's table for a run: planted bugs found, clean programs flagged.

    python3 harness/summary.py <run>:<lang,...> [<run>:<lang,...> ...] [--models sonnet,haiku]

For each language: mutants planted (ok / programs), planting cost; per
reviewer model: planted bugs found (a reported line within 2 lines of a
changed line), clean programs flagged (any bug reported), the reviews'
cost, and the tasks missed or falsely flagged.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def review_file(bug: Path, which: str, model: str) -> Path:
    return bug / (f"review_{which}.json" if model == "sonnet" else f"review_{which}_{model}.json")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    models = ["sonnet"]
    if "--models" in sys.argv:
        models = sys.argv[sys.argv.index("--models") + 1].split(",")
        args = [a for a in args if a != sys.argv[sys.argv.index("--models") + 1]]
    for spec in args:
        run, langs = spec.split(":")
        for lang in langs.split(","):
            bugs = sorted((ROOT / "runs" / run / lang).glob("*/bug/plant.json"))
            plants = [json.loads(b.read_text()) for b in bugs]
            ok = [p for p in plants if p["ok"]]
            pcost = sum(t["cost"] for p in plants for t in p["tries"])
            width = [len(p["lines"]) for p in ok]
            print(f"{run} {lang}: planted {len(ok)}/{len(plants)}, cost {pcost:.2f} USD, "
                  f"changed lines mean {sum(width) / max(1, len(width)):.1f}")
            for model in models:
                found = flagged = n = 0
                cost = 0.0
                missed, false = [], []
                for b in bugs:
                    m, c = review_file(b.parent, "mutant", model), review_file(b.parent, "clean", model)
                    if not (m.exists() and c.exists()):
                        continue
                    rm, rc = json.loads(m.read_text()), json.loads(c.read_text())
                    n += 1
                    cost += rm.get("cost", 0) + rc.get("cost", 0)
                    if rm.get("found"):
                        found += 1
                    else:
                        missed.append(rm["task"])
                    if rc.get("bugs"):
                        flagged += 1
                        false.append(rc["task"])
                print(f"  {model}: found {found}/{n}, clean flagged {flagged}/{n}, cost {cost:.2f} USD")
                if missed:
                    print(f"    missed: {', '.join(missed)}")
                if false:
                    print(f"    flagged clean: {', '.join(false)}")


if __name__ == "__main__":
    main()
