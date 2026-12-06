"""Shared helpers for the tasks' gen.py scripts.

emit(gen_file, inputs) writes tests/NN.in for each input text, runs the
task's ref.py on it, and stores tests/NN.out (stdout) and tests/NN.code
(exit code).

safe_fixed(value, decimals) tells whether an exact rational value prints
the same in every language when formatted with `decimals` fixed digits:
it must lie clearly away from a rounding half-way point, and must not be a
negative value that rounds to zero (which would print as "-0.00").
"""
import math, os, subprocess, sys
from fractions import Fraction


def emit(gen_file, inputs):
    taskdir = os.path.dirname(os.path.abspath(gen_file))
    assert len(inputs) == 10, len(inputs)
    tdir = os.path.join(taskdir, "tests")
    os.makedirs(tdir, exist_ok=True)
    ref = os.path.join(taskdir, "ref.py")
    for i, text in enumerate(inputs, 1):
        base = os.path.join(tdir, f"{i:02d}")
        data = text.encode("ascii")
        with open(base + ".in", "wb") as f:
            f.write(data)
        r = subprocess.run([sys.executable, ref], input=data, capture_output=True)
        with open(base + ".out", "wb") as f:
            f.write(r.stdout)
        with open(base + ".code", "w") as f:
            f.write(f"{r.returncode}\n")
    print(f"{os.path.basename(taskdir)}: wrote {len(inputs)} tests")


def safe_fixed(value, decimals, tol=Fraction(1, 1000)):
    v = Fraction(value) * 10 ** decimals
    frac = v - math.floor(v)
    if abs(frac - Fraction(1, 2)) < tol:
        return False
    if v < 0 and v > -Fraction(1, 2) - tol:
        return False
    return True
