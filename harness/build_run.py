"""Build a solution and run it on a task's hidden tests.

    python3 harness/build_run.py <lang> <source file> <task dir>

Languages: pat (bin/patc, pinned), python (python3), rust (rustc -O).
Graded: stdout byte for byte (trailing whitespace at line ends and the
final newline normalized) and the exit code. stderr is not graded.
"""
import json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIMEOUT = 10


def norm(s: bytes) -> str:
    t = s.decode("utf-8", "replace").replace("\r\n", "\n")
    return "\n".join(l.rstrip() for l in t.rstrip("\n").split("\n"))


def build(lang: str, src: Path):
    """Returns (command to run, compiler error text or None)."""
    d = src.parent
    if lang == "python":
        r = subprocess.run([sys.executable, "-m", "py_compile", str(src)], capture_output=True, text=True)
        return [sys.executable, str(src)], (r.stderr or None) if r.returncode else None
    exe = d / "sol"
    if lang == "rust":
        cmd = ["rustc", "-O", "--edition", "2021", "-o", str(exe), str(src)]
    elif lang == "pat":
        cmd = [str(ROOT / "bin" / "patc"), str(src), "-o", str(exe), "--release"]
    else:
        raise SystemExit(f"unknown language {lang}")
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=d, timeout=600)
    if r.returncode or not exe.exists():
        return None, (r.stdout + r.stderr).strip() or f"compiler exit {r.returncode}"
    return [str(exe)], None


def run_tests(cmd, task: Path):
    """Each test's result: name, ok, and for a failure the details."""
    out = []
    for inp in sorted((task / "tests").glob("*.in")):
        exp = (task / "tests" / (inp.stem + ".out")).read_bytes()
        code_f = task / "tests" / (inp.stem + ".code")
        exp_code = int(code_f.read_text().strip()) if code_f.exists() else 0
        try:
            r = subprocess.run(cmd, stdin=inp.open("rb"), capture_output=True, timeout=TIMEOUT)
            ok = norm(r.stdout) == norm(exp) and r.returncode == exp_code
            res = {"test": inp.stem, "ok": ok}
            if not ok:
                res.update(stdout=r.stdout.decode("utf-8", "replace"), stderr=r.stderr.decode("utf-8", "replace"),
                           code=r.returncode, expected=exp.decode(), expected_code=exp_code)
        except subprocess.TimeoutExpired:
            res = {"test": inp.stem, "ok": False, "timeout": True}
        out.append(res)
    return out


def evaluate(lang: str, src: Path, task: Path) -> dict:
    cmd, err = build(lang, src)
    if err is not None and cmd is None:
        return {"compiled": False, "error": err, "passed": 0, "total": len(list((task / "tests").glob("*.in")))}
    if err is not None:
        return {"compiled": False, "error": err, "passed": 0, "total": len(list((task / "tests").glob("*.in")))}
    tests = run_tests(cmd, task)
    return {"compiled": True, "passed": sum(t["ok"] for t in tests), "total": len(tests), "tests": tests}


if __name__ == "__main__":
    r = evaluate(sys.argv[1], Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve())
    print(json.dumps({k: v for k, v in r.items() if k != "tests"}, indent=1))
    for t in r.get("tests", []):
        if not t["ok"]:
            print("FAIL", t["test"], "timeout" if t.get("timeout") else f"code {t.get('code')}")
