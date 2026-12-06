import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1515)
SYMS = [chr(c) for c in range(33, 127) if not chr(c).isdigit()]


def runs_line(nruns, maxrun, alpha):
    return "".join(rng.choice(alpha) * rng.randint(1, maxrun) for _ in range(nruns))


def enc(line):
    out, i = [], 0
    while i < len(line):
        j = i
        while j < len(line) and line[j] == line[i]:
            j += 1
        out.append(f"{j - i}{line[i]}")
        i = j
    return "".join(out)


def lines(mode, ls):
    return mode + "\n" + "".join(l + "\n" for l in ls)


ENC_BAD = ["abc1", "a b", "x\ty", "9", "AA BB"]
DEC_BAD = ["0A", "03A", "A", "3", "3A 2B", "3 A", "1a2", "-3A", "10", "2AB", "1\t"]

tests = [
    lines("encode", []),
    "Encode\nAAA\n",
    "\nAAA\n",
    lines("encode", ["", "a", "aa", "aAaA", "!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!", "~~--__", "".join(SYMS)]),
    lines("encode", ENC_BAD + ["ok"]),
    lines("decode", ["", "1a", "10x", "1A1A1A", "2A3A", "100-", "1~1!"] + DEC_BAD),
    lines("encode", [runs_line(rng.randint(0, 30), 15, "ABab.") for _ in range(100)]
          + [rng.choice(ENC_BAD) for _ in range(5)]),
    lines("decode", [enc(runs_line(rng.randint(0, 30), 25, SYMS)) for _ in range(100)]
          + [rng.choice(DEC_BAD) for _ in range(5)]),
    lines("encode", [runs_line(rng.randint(500, 3000), 40, "ACGT") for _ in range(27)]),
    lines("decode", [enc(runs_line(rng.randint(10, 100), 2000, "ACGTN#")) for _ in range(12)]),
]
emit(__file__, tests)
