import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1010)
ALPH = "abcABC012_xyzXYZ"


def names(n):
    out = set()
    while len(out) < n:
        out.add("".join(rng.choice(ALPH) for _ in range(rng.randint(1, 4))))
    return sorted(out)


def dag(n, m, cycle=False, singles=0):
    ns = names(n)
    rng.shuffle(ns)                      # hidden topological order: index order
    lines = []
    for _ in range(m):
        i, j = sorted(rng.sample(range(n), 2))
        lines.append(f"{ns[i]} {ns[j]}")
    for _ in range(singles):
        lines.append(rng.choice(ns))
    if cycle:
        i, j = sorted(rng.sample(range(n), 2))
        lines += [f"{ns[i]} {ns[j]}", f"{ns[j]} {ns[i]}"]
    rng.shuffle(lines)
    return "".join(l + "\n" for l in lines)


tests = [
    "",
    "\n   \nsolo\n",
    "a a\n",                                                 # self-loop
    "b a\nb a\na1 a\nab a\nB b\n_ b\n0 _\n",                 # duplicate edge, ASCII order
    "x y\n\ny z extra\nz z\n",                               # invalid line before a cycle
    "  p   q  \nq r\n r  s\n",                               # extra spaces
    dag(30, 60, singles=10),
    dag(40, 100, cycle=True),
    dag(20000, 60000, singles=500),
    dag(3000, 8000) + "tail head\nhead tail\n",
]
emit(__file__, tests)
