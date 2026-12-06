"""Re-run every task's ref.py on its task.md examples and its hidden tests.

    python3 check_refs.py [task set directory]   (default: this file's directory)

Byte-exact comparison of stdout, and of the exit code. Prints one line per
task and a final "N/M OK"; exits 1 if any task fails.
"""
import re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FENCE = re.compile(r"```[a-z]*\n(.*?)```", re.S)
CODE = re.compile(r"Exit code: (\d+)")


def run(ref, data):
    r = subprocess.run([sys.executable, str(ref)], input=data, capture_output=True, timeout=60)
    return r.stdout, r.returncode


def check(task):
    ref = task / "ref.py"
    problems = []
    md = (task / "task.md").read_text()
    examples = md.split("### Example")[1:]
    if len(examples) < 2:
        problems.append("fewer than 2 examples")
    for n, chunk in enumerate(examples, 1):
        blocks = FENCE.findall(chunk)
        code = CODE.search(chunk)
        if len(blocks) < 2 or not code:
            problems.append(f"example {n}: cannot parse")
            continue
        out, rc = run(ref, blocks[0].encode())
        if out != blocks[1].encode() or rc != int(code.group(1)):
            problems.append(f"example {n}: mismatch")
    tests = sorted((task / "tests").glob("*.in"))
    if len(tests) != 10:
        problems.append(f"{len(tests)} tests")
    for t in tests:
        out, rc = run(ref, t.read_bytes())
        exp = t.with_suffix(".out").read_bytes()
        exp_rc = int(t.with_suffix(".code").read_text().strip())
        if out != exp or rc != exp_rc:
            problems.append(f"test {t.stem}: mismatch")
    return problems


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE
    tasks = sorted(p for p in root.iterdir() if p.is_dir() and re.match(r"\d\d-", p.name))
    ok = 0
    for task in tasks:
        problems = check(task)
        if problems:
            print(f"FAIL {task.name}: " + "; ".join(problems))
        else:
            ok += 1
            print(f"OK   {task.name}")
    print(f"{ok}/{len(tasks)} OK")
    sys.exit(0 if ok == len(tasks) else 1)


if __name__ == "__main__":
    main()
