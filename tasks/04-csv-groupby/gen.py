import os, random, re, sys
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit, safe_fixed

rng = random.Random(404)
KEY = re.compile(r"[A-Za-z0-9_]+")
VAL = re.compile(r"-?[0-9]{1,9}")
BAD = ["a,", ",5", "a,1,2", "a;1", "a,1.5", "a,+1", "a b,1", " a,1", "a,1 ", "a,--1",
       "a,1234567890", "a-b,3", "x", "a,1e3", ",", "a,-"]


def fix(lines):
    """Append values to groups whose mean would print ambiguously."""
    groups = {}
    for l in lines:
        p = l.split(",")
        if len(p) == 2 and KEY.fullmatch(p[0]) and VAL.fullmatch(p[1]):
            groups.setdefault(p[0], []).append(int(p[1]))
    extra = []
    for k, v in groups.items():
        while not safe_fixed(Fraction(sum(v), len(v)), 2):
            x = rng.randint(1, 50)
            v.append(x)
            extra.append(f"{k},{x}")
    return lines + extra


def test(lines, header="key,value"):
    return header + "\n" + "".join(l + "\n" for l in fix(lines))


def rand_lines(n, keys, lo, hi, bad_rate):
    out = []
    for _ in range(n):
        if rng.random() < bad_rate:
            out.append(rng.choice(BAD))
        elif rng.random() < 0.02:
            out.append("")
        else:
            v = rng.randint(lo, hi)
            s = str(v)
            if rng.random() < 0.05 and v >= 0:
                s = "0" + s
            out.append(f"{rng.choice(keys)},{s}")
    return out


keys = ["a", "B", "b", "_z", "x1", "X_2", "gene_10", "gene_9"]
tests = [
    "",
    "only,header\n",
    test(["k,5"]),
    test(["k,-7", "k,-8"]),
    test(BAD),
    test(["a,1", "a,2", "a,2", "a,100", "b,-5", "b,5", "", "", "c,000", "c,-0"]),
    test(rand_lines(60, keys, -20, 20, 0.2)),
    test(rand_lines(500, keys, -1000, 1000, 0.1)),
    test(rand_lines(60000, [f"k{i}" for i in range(300)], -999999999, 999999999, 0.05)),
    test(rand_lines(80000, keys, 0, 100000, 0.01)),
]
emit(__file__, tests)
