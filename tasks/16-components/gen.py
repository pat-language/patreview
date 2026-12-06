import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1616)


def test(n, edges):
    return f"{n}\n" + "".join(f"{u} {v}\n" for u, v in edges)


def rand_edges(n, m):
    return [(rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]


def chain(n):
    order = list(range(1, n + 1))
    rng.shuffle(order)
    return list(zip(order, order[1:]))


tests = [
    test(1, []),
    test(5, []),
    test(1, [(1, 1), (1, 1)]),
    test(4, [(4, 3), (2, 1), (1, 2), (3, 3)]),              # equal sizes: order by min
    test(10, [(10, 9), (9, 8), (2, 5), (7, 7)]),
    test(50, rand_edges(50, 30)),
    test(1000, rand_edges(1000, 600)),
    test(5000, chain(5000)),
    test(200000, rand_edges(200000, 80000)),
    test(100000, rand_edges(100000, 40000) + chain(20000)),
]
emit(__file__, tests)
