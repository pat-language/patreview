import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(505)


def rec(i, L, qlo=2, qhi=41, plus="+"):
    s = "".join(rng.choice("ACGTN" if rng.random() < 0.1 else "ACGT") for _ in range(L))
    q = "".join(chr(33 + rng.randint(qlo, qhi)) for _ in range(L))
    return [f"@read{i} len={L}", s, plus, q]


def test(minlen, minq, recs):
    return f"{minlen} {minq}\n" + "".join(l + "\n" for r in recs for l in r)


def many(n, lmin, lmax, start=0):
    out = []
    for i in range(start, start + n):
        lo = rng.randint(0, 30)
        out.append(rec(i, rng.randint(lmin, lmax), lo, rng.randint(lo, 41),
                       rng.choice(["+", "+", f"+read{i}"])))
    return out


# a record whose quality sum is exactly minq * L (boundary: kept)
exact = ["@exact", "ACGT", "+", chr(33 + 20) * 2 + chr(33 + 10) + chr(33 + 30)]
tests = [
    "10 20\n",
    test(1, 0, [["@empty", "", "+", ""], ["@one", "A", "+", "!"]]),
    test(4, 20, [exact, ["@below", "ACGT", "+", chr(33 + 20) * 3 + chr(33 + 19)]]),
    test(5, 25, many(40, 0, 12)),
    test(3, 10, many(5, 3, 20) + [["@r", "ACGT", "+", "III"]] + many(3, 3, 8)),     # length mismatch
    test(3, 10, many(4, 3, 20) + [["r", "ACGT", "+", "IIII"]]),                      # bad header
    test(3, 10, many(6, 3, 20) + [["@r", "ACGU", "+", "IIII"]] + many(2, 3, 9)),     # bad base
    test(2, 15, many(7, 5, 20)) + "@trunc\nACGT\n+\n",                               # truncated
    test(50, 28, many(4000, 20, 150)),
    test(100, 30, many(3000, 50, 220)) + "@x\nAC\n+\n I\n",                          # space in quals
]
emit(__file__, tests)
