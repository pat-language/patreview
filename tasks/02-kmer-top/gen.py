import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(202)


def seq(n, alpha="ACGT"):
    return "".join(rng.choice(alpha) for _ in range(n))


def lines(k, n, seqs):
    return f"{k} {n}\n" + "".join(s + "\n" for s in seqs)


tests = [
    lines(3, 5, []),                                   # no sequences
    lines(5, 3, ["ACGT", "", "NNNNNNNN", "ACGNTACG"]),  # no window long enough
    lines(1, 10, ["ACGTTTTN", "GGGA"]),                # k = 1: only A and C are canonical
    lines(4, 20, ["ACGTACGT", "AATT", "GCGC", "CATG", "TTAA"]),  # palindromes
    lines(2, 16, [seq(40, "ACGTN") for _ in range(5)]),           # many ties
    lines(6, 1, [seq(200) for _ in range(3)]),
    lines(12, 7, [seq(rng.randint(0, 300), "ACGTTTTTN") for _ in range(50)]),
    lines(3, 100, ["AAAAAAAAAAAAAAAAAAAA", "TTTTTTTTTT", "N", "CCCGGG"]),
    lines(8, 25, [seq(rng.randint(100, 5000), "ACGTAAN") for _ in range(100)]),
    lines(11, 30, [seq(5000, "ACGGT") for _ in range(80)] + ["ACGTACGTACGTACGTACGTACGT" * 200]),
]
emit(__file__, tests)
