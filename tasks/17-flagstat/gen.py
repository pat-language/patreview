import os, random, sys
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit, safe_fixed

rng = random.Random(1717)
COMMON_FLAGS = [0, 4, 16, 99, 147, 83, 163, 77, 141, 256, 272, 2048, 2064, 1024, 1123, 1187, 0, 16]


def rec(i, flag, mapq):
    return f"read{i}\t{flag}\tchr{rng.randint(1, 3)}\t{rng.randint(1, 10**6)}\t{mapq}\t50M\t=\t0\t0\tACGT\tIIII"


BAD = ["r\t0\tchr1\t1\t60\t4M\t*\t0\t0\tACGT",          # 10 fields
       "r\t4096\tchr1\t1\t60\t4M\t*\t0\t0\tACGT\tIIII",
       "r\t-1\tchr1\t1\t60\t4M\t*\t0\t0\tACGT\tIIII",
       "r\t0x4\tchr1\t1\t60\t4M\t*\t0\t0\tACGT\tIIII",
       "r\t0\tchr1\t1\t256\t4M\t*\t0\t0\tACGT\tIIII",
       "r\t0\tchr1\t1\t\t4M\t*\t0\t0\tACGT\tIIII",
       "r 0 chr1 1 60 4M * 0 0 ACGT IIII",
       "r\t+4\tchr1\t1\t60\t4M\t*\t0\t0\tACGT\tIIII"]


def body(n, bad_rate, flags=None):
    out = []
    for i in range(n):
        r = rng.random()
        if r < bad_rate:
            out.append(rng.choice(BAD))
        elif r < bad_rate + 0.01:
            out.append(rng.choice(["", "@SQ\tSN:chr1\tLN:1000", "@PG\tID:x"]))
        else:
            flag = rng.choice(COMMON_FLAGS) if rng.random() < 0.8 else rng.randint(0, 4095)
            out.append(rec(i, flag, rng.choice([0, 1, 29, 30, 31, 60, 255, rng.randint(0, 255)])))
    return out


def test(lines):
    """Append unmapped/mapped records until mapped_pct prints unambiguously."""
    def counts():
        tot = mp = 0
        for l in lines:
            if l and not l.startswith("@") and l not in BAD:
                tot += 1
                mp += not int(l.split("\t")[1]) & 4
        return tot, mp
    tot, mp = counts()
    while tot and not safe_fixed(Fraction(100 * mp, tot), 2):
        lines = lines + [rec(len(lines), rng.choice([0, 4]), 60)]
        tot, mp = counts()
    return "".join(l + "\n" for l in lines)


tests = [
    "",
    test(["@HD\tVN:1.6", "", "@SQ\tSN:chr1\tLN:100"]),
    test(BAD),
    test([rec(1, 4, 0)]),
    test([rec(i, f, 30) for i, f in enumerate([0, 4, 4])]),
    test([rec(i, f, q) for i, (f, q) in enumerate([(4095, 255), (3, 29), (65, 30), (129, 31), (1024, 0), (2304, 60)])]),
    test(body(70, 0.1)),
    test(body(700, 0.05)),
    test(body(9000, 0.01)),
    test(body(12000, 0.001)),
]
emit(__file__, tests)
