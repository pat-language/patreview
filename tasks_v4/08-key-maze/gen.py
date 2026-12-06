import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(808)


def maze(h, w, wall=0.3, keys="", doors="", tele=0, door_density=0.0):
    """Random maze: walls, then S, G, keys, doors and teleport pairs on distinct cells."""
    g = [["#" if rng.random() < wall else "." for _ in range(w)] for _ in range(h)]
    free = [(r, c) for r in range(h) for c in range(w)]
    rng.shuffle(free)
    marks = ["S", "G"] + list(keys) + list(doors)
    for d in rng.sample("0123456789", tele):
        marks += [d, d]
    for (r, c), m in zip(free, marks):
        g[r][c] = m
    if door_density:
        for (r, c) in free[len(marks):]:
            if g[r][c] == "." and rng.random() < door_density:
                g[r][c] = rng.choice(doors or "ABCDEF")
    return ["".join(row) for row in g]


def solved(rows):
    """Length of the reference's shortest path, or -1."""
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref.py")],
                       input="".join(x + "\n" for x in rows).encode(), capture_output=True)
    out = r.stdout.decode().split()
    return -1 if out[2] == "no" else int(out[2])


def big(h, w, minlen):
    """A large maze with all six keys and many doors, drawn again until its shortest path is long."""
    while True:
        m = maze(h, w, 0.3, "abcdef", "ABCDEF", 4, 0.06)
        if solved(m) >= minlen:
            return m


def fortress(n):
    """An open maze whose goal sits at the end of a corridor of doors A to F: every key is needed."""
    while True:
        g = [list(row) for row in maze(n, n, 0.2, "abcdef", "", 3)]
        for r in range(n):
            for c in range(n):
                if g[r][c] == "G":
                    g[r][c] = "."
        if any(ch in "abcdef0123456789S" for ch in "".join(g[n - 2][n - 8:]) + "".join(g[n - 1][n - 8:])):
            continue
        g[n - 2][n - 7:] = list("#######")
        g[n - 1][n - 8:] = list(".ABCDEFG")
        m = ["".join(row) for row in g]
        if solved(m) > 0:
            return m


def corrupt(m):
    """Inject one validation error (sometimes several) into a maze."""
    m = list(m)
    r = rng.randrange(len(m))
    kind = rng.randrange(5)
    if kind == 0 and len(m) > 1:
        m[r] = m[r] + "." if rng.random() < 0.5 else m[r][:-1] or "."
    elif kind == 1:
        c = rng.randrange(len(m[r]))
        m[r] = m[r][:c] + rng.choice("xg H*") + m[r][c + 1:]
    elif kind == 2:
        c = rng.randrange(len(m[r]))
        m[r] = m[r][:c] + rng.choice("SGG.") + m[r][c + 1:]
    else:
        c = rng.randrange(len(m[r]))
        m[r] = m[r][:c] + rng.choice("0123456789") + m[r][c + 1:]
    return m


def some(n, f, p=0.15):
    return [corrupt(m) if rng.random() < p else m for m in (f() for _ in range(n))]


def text(mazes, gaps=None):
    parts = []
    for i, m in enumerate(mazes):
        if i:
            parts.append("\n" * (gaps[i] if gaps else 1))
        parts.append("".join(row + "\n" for row in m))
    return "".join(parts)


hand1 = [
    ["S.a", "#A#", "G.."],
    ["SG"],
    ["S#G"],
    ["S.1#1G"],
    ["G", ".", "S"],
    ["S..", "...", "..G"],
]
hand2 = [
    ["S..", "..", "..G"],
    ["S.x", "..G"],
    ["S. ", "..G"],
    ["S.S", "..G"],
    ["S..", "..."],
    ["S1.", ".1G", "2.."],
    ["S1.", ".1G", "11."],
    ["SA", "aG"],
    ["Sb#a", "BA#G"],
    ["S3.", "###", "3.G"],
    ["S.G.S", "x...G"],
]
hand3 = [
    ["S.....", "#####A", "a#G..."],
    ["Sa.A.G", "b#####", "..B.c."],
    ["0S0", "1#1", "GCc"],
    ["S.......", ".######.", ".#a..A#.", ".#.##.#.", "...##..G"],
]

tests = [
    "",
    text(hand1, [0, 1, 2, 1, 3, 1]),
    text(hand2),
    text(hand3),
    text(some(40, lambda: maze(rng.randint(2, 6), rng.randint(2, 6), 0.25, "ab", "AB", rng.randint(0, 2)))),
    text(some(40, lambda: maze(rng.randint(5, 12), rng.randint(5, 12), 0.3, "abc", "ABC", rng.randint(0, 3), 0.05))),
    text(some(30, lambda: maze(rng.randint(10, 25), rng.randint(10, 25), 0.28, "abcdef"[:rng.randint(0, 6)],
                               "ABCDEF"[:rng.randint(0, 6)], rng.randint(0, 5), 0.04))),
    text([fortress(60)]),
    text([big(40, 60, 100), corrupt(big(30, 30, 40)), big(50, 50, 120)]),
    text(some(150, lambda: maze(rng.randint(1, 4), rng.randint(1, 30), 0.2, "a", "A", rng.randint(0, 1)))),
]
emit(__file__, tests)
