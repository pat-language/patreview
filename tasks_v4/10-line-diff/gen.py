import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1010)
WORDS = ["x", "y", "", "}", "{", "return 0;", "int i;", "  i++;", "end", "a b", "a  b", " a b",
         "1 2 3", "0 0 0 exact", "@@ -1 +1 @@", "-", "+", "foo(bar);", "    pass", "  pass", "#"]


def case(a, b, c, mode="exact", n=None, m=None):
    n = len(a) if n is None else n
    m = len(b) if m is None else m
    return f"{n} {m} {c} {mode}\n" + "".join(l + "\n" for l in a + b)


def mutate(a, vocab, rate):
    b = []
    for line in a:
        r = rng.random()
        if r < rate / 3:
            continue
        if r < 2 * rate / 3:
            b.append(rng.choice(vocab))
        else:
            b.append(line)
        if rng.random() < rate / 3:
            b.append(rng.choice(vocab))
    return b


def squash_variant(line):
    if " " in line and rng.random() < 0.5:
        k = rng.randrange(len(line))
        if line[k] == " ":
            return line[:k] + " " * rng.randint(1, 3) + line[k:]
    return line


def random_case(maxn, vocab, rate, mode=None):
    a = [rng.choice(vocab) for _ in range(rng.randint(0, maxn))]
    b = mutate(a, vocab, rate)
    mode = mode or rng.choice(["exact", "squash"])
    if mode == "squash":
        b = [squash_variant(l) for l in b]
    return case(a, b, rng.randint(0, 4), mode)


def cases(k, maxn, vocab, rate, mode=None):
    return "".join(random_case(maxn, vocab, rate, mode) for _ in range(k))


DEGENERATE = (
    case([], [], 0) + case([], [], 9) + case(["a"], [], 0) + case([], ["a"], 0) + case(["a"], ["a"], 3)
    + case(["a"], ["b"], 0) + case(["a", "b"], ["c", "d"], 1) + case([""], [""], 2) + case([""], [], 2)
    + case(["", ""], ["", "", ""], 0) + case(["1 1 0 exact", "x"], ["x", "1 1 0 exact"], 1)
    + case(list("abcdefghij"), list("abcdefghij"), 2)
    + case(list("abcdefghij"), list("Abcdefghij"), 2) + case(list("abcdefghij"), list("abcdefghiJ"), 2)
    + case(list("abcdefghij"), list("abcdeXfghij"), 9) + case(list("abcdefghij"), list("abcdefghij") + ["k"], 0)
    + case(["k"] + list("abcdefghij"), list("abcdefghij"), 0)
    + case(list("abcdefghij"), list("aXcdeYghiZ"), 1) + case(list("abcdefghij"), list("aXcdefYhij"), 2)
    + case(list("abcdefghij"), list("aXcdefgYij"), 2) + case(list("abcabba"), list("cbabac"), 0)
    + case(list("xyxyxy"), list("yxyxyx"), 1) + case(list("aaaa"), list("aa"), 1) + case(list("ab"), list("ba"), 0)
    + "002 0003 1 exact\np\nq\nq\nr\np\n"
)

SQUASH = (
    case(["a  b", " x", "c"], ["a b", "  x", "c"], 1, "squash")
    + case(["a  b", " x", "c"], ["a b", "  x", "c"], 1, "exact")
    + case(["x", "  y", "z"], ["x", "y", "z"], 0, "squash")
    + case(["f(a,  b)", "   g()", "h"], ["f(a, b)", " g()", "h()", "h"], 2, "squash")
    + case(["one two", "three"], ["one   two", "three", "one two"], 0, "squash")
)

tests = [
    "",
    DEGENERATE,
    case(list("abc"), list("abd"), 1) + SQUASH + "3 3 10 exact\na\nb\nc\nd\ne\nf\n",
    SQUASH + case(list("pqrs"), list("pqs"), 2) + "4 3 1 exact\na\nb\nc\nd\nx\n",
    cases(25, 15, WORDS, 0.3, "squash"),
    cases(40, 25, ["x", "y", "z"], 0.4),
    cases(30, 40, WORDS, 0.2) + "\n",
    cases(30, 60, WORDS[:8], 0.15) + "3 3 2 exact x\na\nb\nc\na\nb\nc\n",
    cases(60, 30, ["x", "y"], 0.5, "exact"),
    case(
        *(lambda a: (a, mutate(a, WORDS, 0.08)))([rng.choice(WORDS) for _ in range(650)]), 3, "squash"
    ) + cases(3, 300, ["a", "b", "c", "d"], 0.3, "exact"),
]
emit(__file__, tests)
