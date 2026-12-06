"""Part 1 with tools: a Claude Code session writes each task in pat, with the pat skill.

    python3 harness/agent_write.py <run name> <model> <task dir,...|all> [workers]

The writer is a `claude -p` session (no user instructions, CLAUDE.md
disabled) in an empty work directory holding task.md and the skill
(skill/pat/ copied to .claude/skills/pat/). It may build and run code:
Bash, Read, Write, Edit, Glob, Grep and Skill, with the pinned compiler
(bin/) first on PATH. It ends by writing sol.pat. That program is graded on
the hidden tests (never in the work directory); after a failing grade the
session gets the same feedback as part 1's writers, up to 3 fix rounds.
Each round's sol.pat, the session's reply and the evaluation are kept under
runs/<run>/pat/<task>/. TASKS names the task directory (default tasks/).
"""
import json, os, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_run import evaluate, ROOT
from write import feedback, FIX_ROUNDS

TASKS = ROOT / os.environ.get("TASKS", "tasks")
TOOLS = "Bash,Read,Write,Edit,Glob,Grep,Skill"
BUDGET = "4"
FIRST = ("Solve the task in task.md in the pat language: write the program to sol.pat in this "
         "directory. You can build and run code. When sol.pat is final, reply with one line: DONE.")


def ask(model: str, prompt: str, session: str | None, cwd: Path) -> dict:
    env = dict(os.environ, CLAUDE_CODE_DISABLE_CLAUDE_MDS="1",
               PATH=f"{ROOT / 'bin'}:{os.environ['PATH']}")
    cmd = ["claude", "-p", "--model", model, "--tools", TOOLS, "--allowedTools", TOOLS,
           "--permission-mode", "bypassPermissions", "--strict-mcp-config",
           "--max-budget-usd", BUDGET, "--output-format", "json"]
    cmd += ["--resume", session] if session else []
    for attempt in range(3):
        r = subprocess.run(cmd + [prompt], capture_output=True, text=True, cwd=cwd, env=env, timeout=3600)
        try:
            d = json.loads(r.stdout)
            if d.get("session_id"):
                return d
        except json.JSONDecodeError:
            pass
        time.sleep(20 * (attempt + 1))
    raise RuntimeError(f"claude failed: {r.stdout[-500:]} {r.stderr[-500:]}")


def tool_calls(work: Path) -> list:
    """The session's tool calls, in order (name and the start of the input), from its transcript."""
    calls = []
    for d in (Path.home() / ".claude" / "projects").glob(f"*{work.name}"):
        for f in sorted(d.glob("*.jsonl")):
            for line in f.read_text().splitlines():
                m = json.loads(line)
                if m.get("type") == "assistant":
                    for c in m["message"].get("content", []):
                        if isinstance(c, dict) and c.get("type") == "tool_use":
                            calls.append([c["name"], json.dumps(c["input"])[:200]])
    return calls


def one(run: str, model: str, task: Path) -> dict:
    out = ROOT / "runs" / run / "pat" / task.name
    log = out / "log.json"
    if log.exists():
        return json.loads(log.read_text())
    out.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix=f"patreview-{task.name}-"))
    shutil.copy(task / "task.md", work / "task.md")
    shutil.copytree(ROOT / "skill" / "pat", work / ".claude" / "skills" / "pat")
    session, rounds, cost, turns, prompt = None, [], 0.0, 0, FIRST
    for k in range(FIX_ROUNDS + 1):
        d = ask(model, prompt, session, work)
        session = d["session_id"]
        cost += d.get("total_cost_usd") or 0.0
        turns += d.get("num_turns") or 0
        rd = out / f"round{k}"
        rd.mkdir(exist_ok=True)
        (rd / "reply.md").write_text(str(d.get("result", "")))
        src = rd / "sol.pat"
        sol = work / "sol.pat"
        src.write_text(sol.read_text() if sol.exists() else "")
        ev = evaluate("pat", src, task)
        ev["_task"] = str(task)
        (rd / "eval.json").write_text(json.dumps(ev, indent=1))
        rounds.append({"round": k, "compiled": ev["compiled"], "passed": ev["passed"], "total": ev["total"]})
        if ev["compiled"] and ev["passed"] == ev["total"]:
            break
        prompt = feedback(ev).replace("Write the whole corrected program.",
                                      "Correct sol.pat, then reply with one line: DONE.")
    (out / "tools.json").write_text(json.dumps(tool_calls(work), indent=1))
    shutil.rmtree(work, ignore_errors=True)
    res = {"lang": "pat", "task": task.name, "model": model, "rounds": rounds, "cost_usd": cost,
           "turns": turns, "pat_context": "skill+tools",
           "solved_round": next((r["round"] for r in rounds if r["compiled"] and r["passed"] == r["total"]), None)}
    log.write_text(json.dumps(res, indent=1))
    return res


def main():
    run, model = sys.argv[1], sys.argv[2]
    tasks = sorted(p for p in TASKS.iterdir() if (p / "task.md").exists()) if sys.argv[3] == "all" \
        else [TASKS / t for t in sys.argv[3].split(",")]
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    with ThreadPoolExecutor(workers) as ex:
        for res in ex.map(lambda t: _safe(run, model, t), tasks):
            print(json.dumps(res), flush=True)


def _safe(run, model, task):
    try:
        return one(run, model, task)
    except Exception as e:
        return {"lang": "pat", "task": task.name, "error": str(e)}


if __name__ == "__main__":
    main()
