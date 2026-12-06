import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1818)
SENSE = [a + b + c for a in "ACGT" for b in "ACGT" for c in "ACGT" if a + b + c not in ("TAA", "TAG", "TGA")]


def seq(n, alpha="ACGT"):
    return "".join(rng.choice(alpha) for _ in range(n))


def orf(ncodons):
    return "ATG" + "".join(rng.choice(SENSE) for _ in range(ncodons)) + rng.choice(["TAA", "TAG", "TGA"])


def rec(rid, s, w=60):
    lines = [">" + rid] + [s[i:i + w] for i in range(0, len(s), w)]
    return "".join(l + "\n" for l in lines)


tests = [
    "",
    rec("empty", ""),
    rec("short", "AT") + rec("atg_only", "ATG") + rec("stop_only", "TAA") + rec("min", "ATGTAA"),
    rec("tie", "ATGAAATAA" + "C" + "ATGCCCTGA"),                    # equal length: smaller start
    rec("frames", "C" + orf(5) + "GG" + orf(5) + "A" + orf(6)),
    rec("open_end", orf(3) + "ATG" + "".join(rng.choice(SENSE) for _ in range(50))),
    rec("nested desc text", "ATGATGATGCCCATGTAG") + rec("tab\tid", "TTATGTGA", 3),
    "".join(rec(f"r{i} random", seq(rng.randint(0, 400)), rng.choice([60, 70, 7])) for i in range(60)),
    "".join(rec(f"chr{i}", seq(rng.randint(1000, 30000)) + orf(rng.randint(10, 400)) + seq(500)) for i in range(20)),
    rec("big", seq(200000) + orf(3000) + seq(100000), 80),
]
emit(__file__, tests)
