import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1111)


def graph(n, m, wmax, queries, extra=()):
    edges = [(rng.randint(1, n), rng.randint(1, n), rng.randint(1, wmax)) for _ in range(m)]
    edges += list(extra)
    rng.shuffle(edges)
    qs = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(queries)]
    return (f"{n} {len(edges)}\n" + "".join(f"{u} {v} {w}\n" for u, v, w in edges)
            + f"{len(qs)}\n" + "".join(f"{s} {t}\n" for s, t in qs))


def grid(k, wmax, queries):
    """k x k grid with small weights: many equal-length shortest paths."""
    edges = []
    idx = lambda r, c: r * k + c + 1
    for r in range(k):
        for c in range(k):
            if c + 1 < k:
                edges.append((idx(r, c), idx(r, c + 1), rng.randint(1, wmax)))
                edges.append((idx(r, c + 1), idx(r, c), rng.randint(1, wmax)))
            if r + 1 < k:
                edges.append((idx(r, c), idx(r + 1, c), rng.randint(1, wmax)))
                edges.append((idx(r + 1, c), idx(r, c), rng.randint(1, wmax)))
    qs = [(1, k * k), (k * k, 1)] + [(rng.randint(1, k * k), rng.randint(1, k * k)) for _ in range(queries)]
    return (f"{k * k} {len(edges)}\n" + "".join(f"{u} {v} {w}\n" for u, v, w in edges)
            + f"{len(qs)}\n" + "".join(f"{s} {t}\n" for s, t in qs))


tests = [
    "1 0\n1\n1 1\n",
    "2 0\n2\n1 2\n2 2\n",
    "3 4\n1 2 5\n1 2 3\n2 2 1\n2 3 1\n3\n1 3\n3 1\n1 1\n",          # parallel edges, self-loop
    "4 4\n1 3 1\n3 4 1\n1 2 1\n2 4 1\n2\n1 4\n4 1\n",              # tie: prefer 1 2 4
    graph(10, 25, 3, 10),
    graph(50, 120, 2, 10),
    grid(6, 1, 8),
    grid(30, 2, 8),
    graph(20000, 65000, 1000000, 6),
    graph(5000, 60000, 3, 10),
]
emit(__file__, tests)
