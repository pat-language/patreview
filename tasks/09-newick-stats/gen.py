import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

sys.setrecursionlimit(20000)
rng = random.Random(909)


def name():
    return rng.choice(["", "", "A", "b_1", "Taxon42", "x"]) if rng.random() < 0.8 else ""


def length():
    r = rng.random()
    if r < 0.2:
        return ""
    if r < 0.4:
        return f":{rng.randint(0, 20)}"
    return f":{rng.randint(0, 9)}.{rng.randint(0, 999):0{rng.randint(1, 3)}d}"[:7]


def tree(nleaves):
    if nleaves == 1:
        return name() + length()
    k = rng.randint(2, min(4, nleaves))
    cuts = sorted(rng.sample(range(1, nleaves), k - 1))
    parts = [b - a for a, b in zip([0] + cuts, cuts + [nleaves])]
    return "(" + ",".join(tree(p) for p in parts) + ")" + name() + length()


def caterpillar(depth):
    t = "L0" + length()
    for i in range(depth):
        t = f"({t},L{i + 1}{length()})n{i}{length()}"
    return t


BAD = ["(A,B)", "(A,B);x", "(A:,B);", "(A:.5,B);", "(A:1.,B);", "((A,B);", "(A B);",
       "(A,B));", ";;", "(A,B)C:1:2;", "A-B;", "(A,B);;", ":1;", "(A:1e3,B);", "[A];", "(A,B)C D;"]
GOOD = [";", "(,);", "();", ":0.5;", "((()));", "A:1;", "(A:1,B:2)C:3;", "(((A:1)B:1)C:1)D:1;"]


def lines(ls):
    return "".join(l + "\n" for l in ls)


tests = [
    "",
    lines(["A;"]),
    lines(GOOD),
    lines(BAD),
    lines(rng.sample(GOOD + BAD, 20) + ["", ""] + GOOD[:3]),
    lines([tree(rng.randint(1, 12)) + ";" for _ in range(30)]),
    lines([tree(rng.randint(1, 60)) + ";" if rng.random() < 0.8 else rng.choice(BAD) for _ in range(200)]),
    lines([caterpillar(300) + ";", caterpillar(299), caterpillar(50) + ";"]),
    lines([tree(20000) + ";", tree(30000) + ";"]),
    lines([tree(rng.randint(100, 3000)) + ";" for _ in range(55)]),
]
emit(__file__, tests)
