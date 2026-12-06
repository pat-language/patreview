"""Part 1: an LLM writes each task in each language; up to 3 fix rounds.

    python3 harness/write.py <run name> <model> <lang,...> <task dir,...|all> [workers]

Round 0 is the first try: the writer sees only the task (and, for pat, the
language's specification). It cannot run code. After a failing round it
gets the compiler's output, or the first failing hidden test (input,
expected and actual output, exit codes), and writes the program again.
Each attempt and its evaluation are kept under runs/<run name>/<lang>/<task>/.

PAT_CONTEXT chooses the pat writer's context: `spec` (default: the whole
specification, context/pat/), `guide` (context/guide/pat-guide.md), or
`guide+examples` (the guide and the programs of context/guide/examples/).
TASKS names the task directory (default tasks/).
"""
import json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_run import evaluate, ROOT

FIX_ROUNDS = 3
EXT = {"pat": "pat", "python": "py", "rust": "rs"}
NAME = {"pat": "pat", "python": "Python 3", "rust": "Rust"}
CLIP = 1500


def system_prompt(lang: str) -> str:
    base = (f"You are an expert programmer. You write complete, correct {NAME[lang]} programs. "
            "Reply with the whole program in one fenced code block, nothing after it. You cannot run code.\n")
    if lang == "python":
        return base + "Python 3.12 or later, standard library only. The program is run as `python3 sol.py`.\n"
    if lang == "rust":
        return base + "Rust 2021 edition, standard library only, one file compiled with `rustc -O --edition 2021 sol.rs`.\n"
    ctx = PAT_CONTEXT
    if ctx == "spec":
        return (base + "pat is a new compiled language. Its complete specification follows; "
                "the program is one file compiled with `patc sol.pat -o sol --release`.\n" + pat_spec())
    text = (base + "pat is a new compiled language. A guide for Python and Rust programmers follows"
            + (", then example programs" if ctx == "guide+examples" else "")
            + "; the program is one file compiled with `patc sol.pat -o sol --release`.\n"
            + "\n===== pat-guide.md =====\n" + (ROOT / "context" / "guide" / "pat-guide.md").read_text())
    if ctx == "guide+examples":
        text += "".join(f"\n===== examples/{f.name} =====\n{f.read_text()}"
                        for f in sorted((ROOT / "context" / "guide" / "examples").glob("*.pat")))
    return text


PAT_CONTEXT = os.environ.get("PAT_CONTEXT", "spec")
assert PAT_CONTEXT in ("spec", "guide", "guide+examples"), PAT_CONTEXT
TASKS = ROOT / os.environ.get("TASKS", "tasks")


def pat_spec() -> str:
    """pat's specification (the pinned compiler's spec/*.md), file by file."""
    return "".join(f"\n===== {f.name} =====\n{f.read_text()}" for f in sorted((ROOT / "context" / "pat").glob("*.md")))


def extract(text: str) -> str:
    blocks = re.findall(r"```[A-Za-z0-9_+-]*\n(.*?)```", text, re.S)
    return blocks[-1] if blocks else text


def clip(s: str) -> str:
    return s if len(s) <= CLIP else s[:CLIP] + f"\n... ({len(s) - CLIP} more characters)"


def feedback(ev: dict) -> str:
    if not ev["compiled"]:
        return "The program does not compile. The compiler says:\n```\n" + clip(ev["error"]) + "\n```\nWrite the whole corrected program."
    t = next(t for t in ev["tests"] if not t["ok"])
    if t.get("timeout"):
        return f"The program compiles; it passes {ev['passed']} of {ev['total']} hidden tests. Test {t['test']} exceeded the time limit. Write the whole corrected program."
    inp = Path(ev["_task"]) / "tests" / f"{t['test']}.in"
    return (f"The program compiles; it passes {ev['passed']} of {ev['total']} hidden tests. First failing test:\n"
            f"input:\n```\n{clip(inp.read_text())}\n```\nexpected output (exit code {t['expected_code']}):\n```\n{clip(t['expected'])}\n```\n"
            f"your output (exit code {t['code']}):\n```\n{clip(t['stdout'])}\n```\n"
            + (f"your stderr:\n```\n{clip(t['stderr'])}\n```\n" if t["stderr"].strip() else "")
            + "Write the whole corrected program.")


def ask(model: str, sysp: str, prompt: str, session: str | None, cwd: Path) -> dict:
    env = dict(os.environ, CLAUDE_CODE_DISABLE_CLAUDE_MDS="1")
    cmd = ["claude", "-p", "--model", model, "--tools", "", "--strict-mcp-config", "--output-format", "json"]
    cmd += ["--resume", session] if session else ["--system-prompt", sysp]
    for attempt in range(3):
        r = subprocess.run(cmd + [prompt], capture_output=True, text=True, cwd=cwd, env=env, timeout=900)
        try:
            d = json.loads(r.stdout)
            if not d.get("is_error") and d.get("result"):
                return d
        except json.JSONDecodeError:
            pass
        time.sleep(20 * (attempt + 1))
    raise RuntimeError(f"claude failed: {r.stdout[-500:]} {r.stderr[-500:]}")


def one(run: str, model: str, lang: str, task: Path) -> dict:
    out = ROOT / "runs" / run / lang / task.name
    log = out / "log.json"
    if log.exists():
        return json.loads(log.read_text())
    out.mkdir(parents=True, exist_ok=True)
    sysp = system_prompt(lang)
    prompt = "Task:\n\n" + (task / "task.md").read_text()
    session, rounds, cost = None, [], 0.0
    for k in range(FIX_ROUNDS + 1):
        d = ask(model, sysp, prompt, session, out)
        session = d["session_id"]
        cost += d.get("total_cost_usd") or 0.0
        rd = out / f"round{k}"
        rd.mkdir(exist_ok=True)
        (rd / "reply.md").write_text(d["result"])
        src = rd / f"sol.{EXT[lang]}"
        src.write_text(extract(d["result"]))
        ev = evaluate(lang, src, task)
        ev["_task"] = str(task)
        (rd / "eval.json").write_text(json.dumps(ev, indent=1))
        rounds.append({"round": k, "compiled": ev["compiled"], "passed": ev["passed"], "total": ev["total"]})
        if ev["compiled"] and ev["passed"] == ev["total"]:
            break
        prompt = feedback(ev)
    res = {"lang": lang, "task": task.name, "model": model, "rounds": rounds, "cost_usd": cost,
           **({"pat_context": PAT_CONTEXT} if lang == "pat" else {}),
           "solved_round": next((r["round"] for r in rounds if r["compiled"] and r["passed"] == r["total"]), None)}
    log.write_text(json.dumps(res, indent=1))
    return res


def main():
    run, model, langs = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
    tasks = sorted(p for p in TASKS.iterdir() if (p / "task.md").exists()) if sys.argv[4] == "all" \
        else [TASKS / t for t in sys.argv[4].split(",")]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    jobs = [(l, t) for t in tasks for l in langs]
    with ThreadPoolExecutor(workers) as ex:
        for res in ex.map(lambda j: _safe(run, model, *j), jobs):
            print(json.dumps(res), flush=True)


def _safe(run, model, lang, task):
    try:
        return one(run, model, lang, task)
    except Exception as e:
        return {"lang": lang, "task": task.name, "error": str(e)}


if __name__ == "__main__":
    main()
