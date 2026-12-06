import os, random, sys
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit, safe_fixed

rng = random.Random(303)


def seq(n, alpha="ACGT"):
    return "".join(rng.choice(alpha) for _ in range(n))


def test(w, s, chunks):
    # no window value may sit on a rounding half-way point
    assert all(safe_fixed(Fraction(g, w), 4) for g in range(w + 1)), w
    return f"{w} {s}\n" + "".join(c + "\n" for c in chunks)


def wrap(x, n):
    return [x[i:i + n] for i in range(0, len(x), n)]


tests = [
    test(5, 1, []),                               # no sequence
    test(10, 3, ["ACGTACG"]),                     # shorter than W
    test(1, 1, ["GCATNgcatn"]),
    test(7, 7, ["ACGTACG", "", "TTTGGGC"]),       # exactly two windows, empty line inside
    test(3, 5, wrap(seq(40, "ACGTNacgtn"), 9)),   # step larger than window
    test(13, 2, wrap(seq(100, "GGCCAT"), 60)),
    test(21, 1, [seq(500)]),
    test(250, 100, wrap(seq(20000, "ACGTNgc"), 70)),
    test(77, 33, wrap(seq(400000, "ACGTacgtGGCC"), 80)),
    test(1000, 11, [seq(600000, "ACGTTA")]),
]
emit(__file__, tests)
