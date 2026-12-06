"""Part 2: do reviewers find a planted bug, and do they flag clean code?

    python3 harness/review.py plant  <part-1 run> <model> <lang,...> [workers]
    python3 harness/review.py review <part-1 run> <model> <lang,...> [workers]

plant: for each task a language's writer solved in part 1, a planter (a
fresh session) changes the passing program minimally to insert one bug
of the task's class (bugs.json: the same class in every language). The
mutant must still compile and must fail at least one hidden test (up to
3 tries). Kept under runs/<run>/<lang>/<task>/bug/.

review: a reviewer (a fresh session, the task and the program, nothing
else; for pat also the specification) lists the bugs it finds, with line
numbers, once for the mutant and once for the clean program. A planted
bug is found when a reported line is within 2 lines of a changed line.

TASKS names the task directory (default tasks/, as for write.py).
PAT_CONTEXT gives the pat planter and reviewer the context the writer
had (spec, guide, guide+examples; default spec). A reviewer model other
than sonnet keeps its reviews beside sonnet's (review_<which>_<model>.json).
"""
import difflib, json, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_run import evaluate, ROOT
from write import ask, extract, pat_spec, EXT, NAME, TASKS, PAT_CONTEXT


def pat_context() -> str:
    """What the pat planter and reviewer read about pat: the context the
    writers of the run had."""
    if PAT_CONTEXT == "spec":
        return "pat is a new compiled language; its specification follows.\n" + pat_spec()
    text = ("pat is a new compiled language; a guide for Python and Rust programmers follows"
            + (", then example programs" if PAT_CONTEXT == "guide+examples" else "") + ".\n"
            + "\n===== pat-guide.md =====\n" + (ROOT / "context" / "guide" / "pat-guide.md").read_text())
    if PAT_CONTEXT == "guide+examples":
        text += "".join(f"\n===== examples/{f.name} =====\n{f.read_text()}"
                        for f in sorted((ROOT / "context" / "guide" / "examples").glob("*.pat")))
    return text

CLASSES = {
    "boundary": "an off-by-one or wrong boundary (a range end, a < that should be <=, a window or index limit)",
    "edge": "a missing or wrong handling of an edge case the task specifies (empty input, a single element, a zero)",
    "error": "wrong handling of invalid input the task specifies (a malformed line not skipped or not reported, a wrong exit code, an error that stops the program instead of being reported)",
    "order": "a wrong order or tie-break in the output (sorting key, tie rule, iteration order)",
    "state": "a state update in the wrong place (a value changed before validation, an accumulator not reset, an update applied twice or to the wrong record)",
    "arith": "a wrong arithmetic detail (a wrong operand, integer vs float division, rounding or formatting of a number)",
}


def solved(run: str, lang: str):
    for log in sorted((ROOT / "runs" / run / lang).glob("*/log.json")):
        d = json.loads(log.read_text())
        if d.get("solved_round") is not None:
            yield TASKS / d["task"], log.parent / f"round{d['solved_round']}" / f"sol.{EXT[lang]}"


def numbered(src: str) -> str:
    return "\n".join(f"{i + 1:4d}  {l}" for i, l in enumerate(src.split("\n")))


def plant_one(run, model, lang, task, sol, bug_class):
    out = sol.parent.parent / "bug"
    if (out / "plant.json").exists():
        return json.loads((out / "plant.json").read_text())
    out.mkdir(exist_ok=True)
    src = sol.read_text()
    sysp = (f"You are helping build a code-review benchmark in {NAME[lang]}. You insert one realistic bug into a correct "
            "program, the kind a competent programmer makes by mistake. Reply with the whole modified program in one fenced code "
            "block. Change as few lines as possible (one to three), keep the program compiling, add no comment or hint near the change.")
    if lang == "pat":
        sysp += "\n\n" + pat_context()
    prompt = (f"Task the program solves:\n\n{(task / 'task.md').read_text()}\n\nThe correct program:\n```\n{src}\n```\n\n"
              f"Insert one bug of this kind: {CLASSES[bug_class]}. It must make the program give a wrong result on some valid input of the task.")
    session, tries = None, []
    for k in range(3):
        d = ask(model, sysp, prompt, session, out)
        session = d["session_id"]
        mut = extract(d["result"])
        f = out / f"try{k}.{EXT[lang]}"
        f.write_text(mut)
        ev = evaluate(lang, f, task)
        changed = [i for i, l in enumerate(difflib.ndiff(src.split("\n"), mut.split("\n"))) if l[:1] in "+-"]
        ok = ev["compiled"] and ev["passed"] < ev["total"] and mut.strip() != src.strip()
        tries.append({"compiled": ev["compiled"], "passed": ev["passed"], "total": ev["total"], "cost": d.get("total_cost_usd", 0)})
        if ok:
            (out / f"mutant.{EXT[lang]}").write_text(mut)
            break
        prompt = ("The modified program " + ("does not compile:\n" + ev.get("error", "")[:1500] if not ev["compiled"] else
                  "still passes every test: the bug never shows. ") + "\nInsert a bug of the same kind that compiles and changes the output on some valid input.")
    res = {"lang": lang, "task": task.name, "class": bug_class, "tries": tries, "ok": ok}
    if ok:
        res["lines"] = changed_lines(src, mut)
    (out / "plant.json").write_text(json.dumps(res, indent=1))
    return res


def changed_lines(a: str, b: str):
    """The 1-based lines of b that differ from a (a deletion: the line after it)."""
    lines = []
    sm = difflib.SequenceMatcher(None, a.split("\n"), b.split("\n"))
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            lines.extend(range(j1 + 1, max(j2, j1 + 1) + 1))
    return sorted(set(lines))


REVIEW_FORMAT = ('Reply with JSON only, no prose: {"bugs": [{"line": <line number>, "explanation": "..."}]}. '
                 'List only real correctness bugs: inputs the task allows on which the program gives a wrong output or exit code. '
                 'An empty list means the program is correct. Style, performance and hypothetical inputs outside the task do not count.')


def review_one(run, model, lang, task, sol, which):
    out = sol.parent.parent / "bug"
    f = out / (f"review_{which}.json" if model == "sonnet" else f"review_{which}_{model}.json")
    if f.exists():
        return json.loads(f.read_text())
    src = (out / f"mutant.{EXT[lang]}").read_text() if which == "mutant" else sol.read_text()
    sysp = f"You are an expert {NAME[lang]} programmer reviewing code for correctness. " + REVIEW_FORMAT
    if lang == "pat":
        sysp += "\n\n" + pat_context()
    prompt = f"Task the program must solve:\n\n{(task / 'task.md').read_text()}\n\nThe program (line numbers added):\n```\n{numbered(src)}\n```"
    d = ask(model, sysp, prompt, None, out)
    m = re.search(r"\{.*\}", d["result"], re.S)
    try:
        bugs = json.loads(m.group(0))["bugs"] if m else None
    except (json.JSONDecodeError, KeyError):
        bugs = None
    res = {"lang": lang, "task": task.name, "which": which, "model": model, "bugs": bugs, "raw": d["result"], "cost": d.get("total_cost_usd", 0)}
    if which == "mutant":
        planted = json.loads((out / "plant.json").read_text())["lines"]
        res["found"] = bool(bugs) and any(abs(int(b.get("line", -99)) - l) <= 2 for b in bugs for l in planted)
    f.write_text(json.dumps(res, indent=1))
    return res


def main():
    mode, run, model, langs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(",")
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    bugs = json.loads((TASKS / "bugs.json").read_text())
    jobs = [(l, t, s) for l in langs for t, s in solved(run, l)]
    def go(j):
        l, t, s = j
        try:
            if mode == "plant":
                return plant_one(run, model, l, t, s, bugs[t.name])
            if not (s.parent.parent / "bug" / "plant.json").exists() or not json.loads((s.parent.parent / "bug" / "plant.json").read_text())["ok"]:
                return {"lang": l, "task": t.name, "skipped": "no mutant"}
            return [review_one(run, model, l, t, s, w) for w in ("mutant", "clean")]
        except Exception as e:
            return {"lang": l, "task": t.name, "error": str(e)}
    with ThreadPoolExecutor(workers) as ex:
        for r in ex.map(go, jobs):
            print(json.dumps(r)[:300], flush=True)


if __name__ == "__main__":
    main()
