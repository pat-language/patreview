import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit
import importlib.util

rng = random.Random(303)
HERE = os.path.dirname(os.path.abspath(__file__))

# The reference, instrumented: every value must fit in 64 bits and every exponent be <= 64.
spec = importlib.util.spec_from_file_location("exprref", os.path.join(HERE, "ref.py"))
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)
_arith = ref.arith


class Broken(Exception):
    pass


def checked(op, a, b):
    if op == "^" and b > 64:
        raise Broken
    v = _arith(op, a, b)
    if not -2 ** 63 <= v < 2 ** 63:
        raise Broken
    return v


ref.arith = checked


def step(line, env):
    """Processes one line like the reference; False if it breaks the 64-bit promise."""
    if line.strip(" ") == "":
        return True
    for tok in ref.tokenize(line):
        if tok[0] == "num" and len(tok[1]) > 18:
            return False
    try:
        target, tree = ref.Parser(line).line()
        value = ref.evaluate(tree, env)
    except (ref.ParseError, ref.EvalError):
        return True
    except Broken:
        return False
    if target is not None:
        env[target] = value
    return True


def check_all(text):
    env = {}
    for line in text.split("\n")[:-1]:
        assert step(line, env), line


NAMES = ["x", "y", "z", "n", "total", "_t", "a1", "Big", "count_2"]


def sp():
    return rng.choice(["", "", " ", " ", "  "])


def literal():
    r = rng.random()
    if r < 0.6:
        return str(rng.randint(0, 12))
    if r < 0.8:
        return str(rng.randint(0, 10 ** 6))
    if r < 0.9:
        return "0" * rng.randint(1, 3) + str(rng.randint(0, 99))
    return str(rng.randint(10 ** 12, 10 ** 17))


class Gen:
    def __init__(self, names, undefined_rate):
        self.names = names
        self.undefined_rate = undefined_rate

    def expr(self, d):
        s = self.term(d)
        for _ in range(rng.choice([0, 0, 1, 1, 2, 3]) if d > 0 else 0):
            s += sp() + rng.choice("+-") + sp() + self.term(d - 1)
        return s

    def term(self, d):
        s = self.factor(d)
        for _ in range(rng.choice([0, 0, 1, 2]) if d > 0 else 0):
            s += sp() + rng.choice("*/%") + sp() + self.factor(d - 1)
        return s

    def factor(self, d):
        if rng.random() < 0.15:
            return "-" + sp() + self.factor(d)
        return self.power(d)

    def power(self, d):
        s = self.atom(d)
        if rng.random() < 0.12:
            exp = rng.choice([str(rng.randint(0, 4)), str(rng.randint(0, 4)), "-" + str(rng.randint(0, 2)),
                              "(" + self.expr(0) + ")"])
            s += sp() + "^" + sp() + exp
        return s

    def atom(self, d):
        r = rng.random()
        if d > 0 and r < 0.25:
            return "(" + sp() + self.expr(d - 1) + sp() + ")"
        if r < 0.55 and (self.names or self.undefined_rate):
            if self.names and rng.random() >= self.undefined_rate:
                return rng.choice(self.names)
            return rng.choice(NAMES)
        return literal()


JUNK = ["$", "#", "\t", "=", ")", "(", "+", "*", "^", "x", "7", "!", ".", "1.5", "a b"]


def mutate(line):
    if line.strip() == "":
        return line + rng.choice(JUNK)
    r = rng.random()
    if r < 0.35 and len(line) > 1:
        i = rng.randint(0, len(line) - 1)
        return line[:i] + line[i + 1:]
    if r < 0.7:
        i = rng.randint(0, len(line))
        return line[:i] + rng.choice(JUNK) + line[i:]
    if r < 0.85:
        return line[:rng.randint(1, len(line))]
    return line + rng.choice([" +", " ( ", "-", " ^", " = 2", "  "])


def script(n, depth, error_rate, undefined_rate):
    env, out = {}, []
    while len(out) < n:
        g = Gen(sorted(env), undefined_rate)
        r = rng.random()
        if r < 0.03:
            line = rng.choice(["", "   "])
        elif r < 0.3:
            line = sp() + rng.choice(NAMES) + sp() + "=" + sp() + g.expr(depth) + sp()
        else:
            line = sp() + g.expr(depth) + sp()
        if rng.random() < error_rate:
            line = mutate(line)
        if rng.random() < error_rate / 3:
            line += rng.choice([" / 0", " % (1 - 1)", " / (" + rng.choice(NAMES) + " - " + rng.choice(NAMES) + ")"])
        trial = dict(env)
        if step(line, trial):
            env = trial
            out.append(line)
    return "".join(l + "\n" for l in out)


def lines(ls):
    return "".join(l + "\n" for l in ls)


columns = lines([
    "1 +   ", ")", "(", "=", "x =", "= 1", "x = = 1", "()", "1 (2)", "x(1)", "-", "- -", "2^", "^2",
    "1 ^ ^ 2", "1\t+ 2", "# comment", "1 2 $", "x = 1 $", "9x = 1", "a=b=c", "((((1)))", "1))",
    "  3 * * 4", "(1 + 2) (3)", "x y", "007abc", "x = (", "4 - - - ", "5 %", "1 + (2 * (3 - )) ", "_ = ",
    "abc_9 = 12 34", "1 = x", "(x) = 2", "x == 2", "2 ^ = 3", "@", "a = 1;", "1,2",
])

evaluation = lines([
    "x = 5", "x = x / 0", "x", "x = x * x", "x", "-7 / 2", "7 / -2", "-7 / -2", "-7 % 2", "7 % -2", "-7 % -2",
    "0 / -3", "0 % 5", "0^0", "0^7", "(-2)^63", "2^62", "-2^62", "(-1)^64", "1^64", "999999999999999999 * 9",
    "-999999999999999999 * 9 - 99999999999999999", "1/0 + y", "y + 1/0", "(1/0)^-1", "q^-1", "2 ^ - w",
    "2^(0-1)", "2^-0", "3 ^ -1 ^ 2", "2^-1^0", "000", "-0", "--0", "-(-(-(4)))", "y = 0", "10 % y", "y ^ y",
    "big = 3^38", "big * 2 - big", "big / 3^37", "x = big % 1000", "x",
])

deep = lines([
    "(" * 60 + "1" + ")" * 60,
    "(" * 60 + "1" + ")" * 59,
    "-" * 80 + "3",
    "2" + "^1" * 200,
    " + ".join(str(i) for i in range(1, 300)),
    " - ".join(str(i) for i in range(1, 250)) + " -",
    "n = " + " * ".join(["1"] * 300 + ["2"] * 20),
    "n" + " / 2" * 25,
])

tests = [
    "",
    lines(["", "  ", "42", "   ", "  _ = 7  ", "_"]),
    columns,
    evaluation,
    deep,
    script(30, 2, 0.3, 0.1),
    script(300, 3, 0.15, 0.05),
    script(1500, 4, 0.2, 0.05),
    script(4000, 2, 0.1, 0.02),
    script(600, 6, 0.4, 0.2),
]
for t in tests:
    check_all(t)
emit(__file__, tests)
