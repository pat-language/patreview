import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1414)
BAD = ["", "x", "+5", "5 ", " 5", "1.5", "--3", "-", "1e3", "1234567890123", "0x1f", "3,4"]


def test(b, vals):
    return f"{b}\n" + "".join(f"{v}\n" for v in vals)


def mixed(n, gen, bad_rate):
    return [rng.choice(BAD) if rng.random() < bad_rate else gen() for _ in range(n)]


tests = [
    test(5, []),
    test(5, ["", "abc"]),
    test(1, [0]),
    test(7, [-1, -7, -8, 0, 6, 7, -14, -15]),          # floor division boundaries
    test(10, [5] * 3 + [100] + ["-0", "007", "-007"]),  # many empty bins, leading zeros
    test(4, BAD + [1, 2, 3]),
    test(3, mixed(200, lambda: int(rng.gauss(0, 15)), 0.05)),
    test(100, mixed(3000, lambda: rng.randint(-5000, 5000), 0.02)),
    test(1000, mixed(80000, lambda: int(rng.gauss(10**6, 20000)), 0.001)),
    test(999999999999, [999999999999, -999999999999, 0, 1, -1] * 1000 + [123456789012] * 7),
]
emit(__file__, tests)
