import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1515)
ALPHA = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"


def sp():
    return " " * rng.choice([1, 1, 1, 2])


def names(n):
    out = set()
    while len(out) < n:
        out.add("".join(rng.choice(ALPHA[:26] if rng.random() < 0.8 else ALPHA)
                        for _ in range(rng.randint(1, 4))))
    out = sorted(out)
    rng.shuffle(out)
    return out


def dag(n, maxdeps, maxdur, window=None):
    """Jobs in a hidden topological order: each depends only on earlier ones."""
    ns = names(n)
    jobs = []
    for i, name in enumerate(ns):
        lo = 0 if window is None else max(0, i - window)
        pool = ns[lo:i]
        deps = rng.sample(pool, min(len(pool), rng.randint(0, maxdeps)))
        jobs.append([name, rng.randint(1, maxdur), deps])
    return jobs


def text(k, jobs, shuffle=True):
    jobs = list(jobs)
    if shuffle:
        rng.shuffle(jobs)
    lines = [f"workers {k}"]
    for name, d, deps in jobs:
        lines.append(sp().join([name, str(d)] + deps))
        if rng.random() < 0.02:
            lines.append(rng.choice(["", "   "]))
    return "".join(l + "\n" for l in lines)


def with_cycles(n, extra):
    """A DAG plus a few backward edges: several overlapping cycles."""
    jobs = dag(n, 3, 9, window=8)
    idx = {j[0]: i for i, j in enumerate(jobs)}
    for _ in range(extra):
        i = rng.randrange(len(jobs))
        j = rng.randrange(i + 1, min(len(jobs), i + 12)) if i + 1 < len(jobs) else None
        if j is not None and jobs[j][0] not in jobs[i][2]:
            jobs[i][2].append(jobs[j][0])
    assert idx
    return jobs


tests = [
    "workers 0\na 1\n",
    "workers 2\na 1\nb 2 a\na 3\nc 1 b\nd x1 a\ne 1 zz\n",
    "workers 3\n\n  \n",
    "workers 2\na 1\nb 2 a\ne 1 a zz e\nc 2 c\nf 1 b b\ng 1 g h\nh 1 g\n",
    text(3, with_cycles(40, 4)),
    # d lies on a cycle with b but only through c: the smallest successor on a cycle is not enough
    "workers 004\nZ 1 b\nb 1 q c\nc 1 e d\nd 1 c\ne 2 b\nq 2 b\nB 1 Z\nx 1 y\ny 1 x\n",
    "workers 1\nsolo 7\n",
    text(3, dag(60, 3, 4)),
    text(8, dag(2000, 4, 50, window=60)),
    text(20, dag(1500, 3, 10 ** 9, window=200)),
]
emit(__file__, tests)
