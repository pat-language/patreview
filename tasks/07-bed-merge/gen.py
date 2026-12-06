import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(707)
BAD = ["chr1\t5", "chr1\t5\t3", "chr1\t-1\t4", "chr1\t+1\t4", "chr1 1\t2\t3", "\t1\t2",
       "chr1\t1\t2\t", "chr1\t1.5\t3", "chr1\t1\t2\tx", "chr1  1  2", "chr1\t\t2", "chr1\t1\t2 "]


def rand(n, chroms, span, maxlen, bad_rate=0.0):
    out = []
    for _ in range(n):
        r = rng.random()
        if r < bad_rate:
            out.append(rng.choice(BAD))
        elif r < bad_rate + 0.01:
            out.append(rng.choice(["", "# comment", "#chr1\t1\t2"]))
        else:
            s = rng.randint(0, span)
            out.append(f"{rng.choice(chroms)}\t{s}\t{s + rng.randint(0, maxlen)}")
    return "".join(l + "\n" for l in out)


tests = [
    "",
    "# only a comment\n\n",
    "chrM\t0\t0\n",
    "c\t1\t5\nc\t5\t8\nc\t8\t8\nc\t9\t10\nc\t0\t1\n",           # touching chain, zero-length
    "a\t10\t20\na\t12\t15\na\t10\t20\na\t0\t100\nb\t3\t4\n",     # containment, duplicates
    "".join(l + "\n" for l in BAD) + "x\t1\t2\n",
    rand(40, ["chr1", "chr2", "chr10", "chrX", "Chr1"], 200, 20, 0.15),
    rand(300, ["chr1", "chr2", "chr3"], 100000, 50, 0.05),
    rand(40000, [f"chr{i}" for i in range(1, 23)] + ["chrX", "chrY"], 10**7, 3000, 0.01),
    rand(40000, ["chr1", "chr2"], 10**8, 500, 0.002),
]
emit(__file__, tests)
