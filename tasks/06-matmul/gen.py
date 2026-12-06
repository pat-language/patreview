import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(606)


def mat(r, c, lo=-9, hi=9):
    return [[rng.randint(lo, hi) for _ in range(c)] for _ in range(r)]


def fmt(m, sep=" "):
    return f"{len(m)} {len(m[0])}\n" + "".join(sep.join(map(str, row)) + "\n" for row in m)


tests = [
    fmt([[7]]) + fmt([[-6]]),
    fmt(mat(1, 5)) + fmt(mat(5, 1)),
    fmt(mat(4, 1)) + fmt(mat(1, 3, -1000, 1000), sep="   "),     # multiple spaces
    fmt(mat(3, 4)) + fmt(mat(3, 4)),                             # mismatch
    "2 2\n1 2\n3 4\n2 2\n+3 4\n5 6\n",                     # bad token
    fmt(mat(2, 3)) + "3 2\n1 2\n3 4\n",                          # missing row
    fmt(mat(2, 2)) + fmt(mat(2, 2)) + "\n",                      # extra empty line
    "2 3\n1 2 3\n4 5\n3 3\n1 0 0\n0 1 0\n0 0 1\n",                # short row, also mismatch-free
    fmt(mat(60, 100, -1000, 1000)) + fmt(mat(100, 80, -1000, 1000)),
    fmt(mat(100, 100, -1000, 1000)) + fmt(mat(100, 100, -1000, 1000)),
]
emit(__file__, tests)
