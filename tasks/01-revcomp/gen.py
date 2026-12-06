import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(101)


def seq(n, alpha="ACGT"):
    return "".join(rng.choice(alpha) for _ in range(n))


def rec(h, s, w):
    lines = [">" + h]
    if s:
        lines += [s] if w == 0 else [s[i:i + w] for i in range(0, len(s), w)]
    return "\n".join(lines) + "\n"


tests = [
    "",
    ">empty\n",
    rec("exact60 one line", seq(60), 0),
    rec("x61", seq(61), 61) + rec("x120", seq(120), 7),
    rec("lower mixed", seq(150, "ACGTNacgtn"), 50),
    ">a\nACGT\n\nGGCC\n\n>b desc here\n\n" + seq(59) + "\n>c\n" + seq(1) + "\n\n",
    "".join(rec(f"r{i} x", seq(rng.randint(0, 200)), rng.choice([0, 60, 70, 13])) for i in range(30)),
    rec("single", "n", 0),
    "".join(rec(f"chr{i}", seq(rng.randint(50000, 120000), "ACGTN"), 80) for i in range(5)),
    rec("big unwrapped", seq(300000, "ACGTacgt"), 0),
]
emit(__file__, tests)
