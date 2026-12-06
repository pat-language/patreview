import os, random, sys
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit, safe_fixed

rng = random.Random(2020)
BAD = ["x", "x 1 2", "x 1.5", "x +3", "? ", "?", "? a b", "a-b 3", "x 12345678", "x --1", "?x 1", "x 1e3"]


class Exact:
    """Exact running sums, to keep only queries whose printed values are unambiguous."""

    def __init__(self):
        self.d = {}

    def add(self, k, x):
        n, s, ss = self.d.get(k, (0, 0, 0))
        self.d[k] = (n + 1, s + x, ss + x * x)

    def safe(self, k):
        n, s, ss = self.d.get(k, (0, 0, 0))
        if n == 0:
            return True
        if s == 0:
            return False     # an exact zero mean may come out of a float method as -0.0000
        ok = safe_fixed(Fraction(s, n), 4)
        if n >= 2:
            ok = ok and safe_fixed(Fraction(n * ss - s * s, n * (n - 1)), 4)
        return ok


def stream(n, keys, lo, hi, qrate, bad_rate):
    ex = Exact()
    out = []
    for _ in range(n):
        r = rng.random()
        k = rng.choice(keys)
        sp = " " * rng.choice([1, 1, 2])
        if r < bad_rate:
            out.append(rng.choice(BAD))
        elif r < bad_rate + qrate:
            if ex.safe(k):
                out.append(f"?{sp}{k}")
        elif r < bad_rate + qrate + 0.01:
            out.append(rng.choice(["", "  "]))
        else:
            x = rng.randint(lo, hi)
            ex.add(k, x)
            out.append(f"{k}{sp}{x}")
    for k in keys:   # final summary must be unambiguous too
        while not ex.safe(k):
            x = rng.randint(lo, hi)
            ex.add(k, x)
            out.append(f"{k} {x}")
    return "".join(l + "\n" for l in out)


tests = [
    "",
    "? a\n\n",
    "a 5\n? a\n",
    "a -1\na 1\n? a\nb 7\nb 7\nb 7\n? b\nc 0\nc -0\nc 0000000\n? c\n",
    "".join(l + "\n" for l in BAD) + "x 2\nx 4\n",
    stream(60, ["a", "b", "B", "_k"], -10, 10, 0.3, 0.1),
    stream(800, ["k1", "k2", "k10", "Z"], -1000, 1000, 0.1, 0.03),
    stream(5000, [f"g{i}" for i in range(50)], -1000, 1000, 0.05, 0.01),
    stream(60000, [f"s{i}" for i in range(300)], -1000, 1000, 0.02, 0.005),
    stream(70000, ["only"], 0, 100, 0.01, 0.001),
]
emit(__file__, tests)
