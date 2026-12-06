import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(808)


def rs(n, alpha="ACGT"):
    return "".join(rng.choice(alpha) for _ in range(n))


def mutate(s, rate, alpha="ACGT"):
    out = []
    for c in s:
        r = rng.random()
        if r < rate / 3:
            continue                                  # deletion
        if r < 2 * rate / 3:
            out.append(rng.choice(alpha))             # substitution
        elif r < rate:
            out.append(c + rng.choice(alpha))         # insertion
        else:
            out.append(c)
    return "".join(out)


def t(a, b):
    return f"{a}\n{b}\n"


base = rs(700)
tests = [
    t("", ""),
    t("", "abc"),
    t("Hello", ""),
    t("a", "A"),
    t("AAAA", "AA"),                          # many equal-cost gap placements
    t("abcabc", "cbacba"),
    t(rs(30, "ab"), rs(25, "ab")),
    t(rs(120, "xyzXYZ"), rs(140, "xyzXYZ")),
    t(base, mutate(base, 0.15)),
    t(rs(650, "AC"), rs(700, "AC")),
]
emit(__file__, tests)
