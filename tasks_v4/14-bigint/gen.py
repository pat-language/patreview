import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1414)
OPS = "+-*/%^<=>"


def tdiv(a, b):
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def check(line):
    """Assert the statement's promises: operands of at most 1001 characters, results of at most 4000 digits."""
    toks = line.split()
    if len(toks) != 3:
        return
    a, op, b = toks
    ok = lambda t: t.lstrip("-").isdigit() and t.count("-") <= 1 and not t.startswith("--")
    for t in (a, b):
        assert len(t.lstrip('-')) <= 1000, line[:50]
    if not (ok(a) and ok(b) and op in OPS):
        return
    x, y = int(a), int(b)
    if op in "/%" and y == 0 or op == "^" and not 0 <= y <= 9999:
        return
    if op == "^":
        assert x in (-1, 0, 1) or y * (len(str(abs(x))) - 1) < 4000, line[:50]
        r = x ** y
    else:
        r = {"+": x + y, "-": x - y, "*": x * y, "/": tdiv(x, y) if op == "/" else 0,
             "%": x - y * tdiv(x, y) if op == "%" else 0}.get(op, 0)
    assert len(str(abs(r))) <= 4000, line[:50]


def digits(k):
    s = str(rng.randint(1, 9)) + "".join(rng.choice("0123456789") for _ in range(k - 1))
    return s


def num(lo, hi, zeros=0.1):
    k = rng.randint(lo, hi)
    s = rng.choice([digits(k), digits(k), digits(k), "9" * k, "1" + "0" * (k - 1), "0"])
    if rng.random() < zeros:
        s = ("0" * rng.randint(1, 3) + s)[-1000:]
    return ("-" if rng.random() < 0.45 else "") + s


def expr(lo, hi):
    op = rng.choice(OPS)
    a, b = num(lo, hi), num(lo, hi)
    if op in "/%" and rng.random() < 0.6:
        b = num(max(1, lo // 2), max(1, hi // 2))
    if op == "^":
        a = num(1, 6)
        b = str(rng.randint(0, min(4000 // len(a), 4 * hi)))
    if op in "<=>" and rng.random() < 0.4:
        b = a if rng.random() < 0.5 else a[:-1] + rng.choice("0123456789")
    return f"{a} {op} {b}"


BAD = ["+5", "--5", "5-", "1.0", "-", "0x1F", "1e9", "abc", "+"]
BADOP = ["**", "//", "x", "<=", "==", "plus", "mod"]


def broken(lo, hi):
    a, op, b = expr(lo, hi).split()
    r = rng.randrange(7)
    if r == 0:
        return f"{a} {op}"
    if r == 1:
        return f"{a} {op} {b} {rng.choice(OPS)}"
    if r == 2:
        return f"{rng.choice(BAD[:9])} {op} {b}"
    if r == 3:
        return f"{a} {rng.choice(BADOP)} {b}"
    if r == 4:
        return f"{a} {op} {rng.choice(BAD[:9])}"
    if r == 5:
        return f"{a} {rng.choice('/%')} {rng.choice(['0', '-0', '000', '-00'])}"
    return f"{a} ^ {rng.choice(['-1', '10000', '-0001', '00010000', '99999', num(30, 60)])}"


def spaced(line):
    toks = line.split()
    sp = lambda: " " * rng.choice([1, 1, 1, 2, 3])
    return sp()[:rng.randint(0, 1)] + sp().join(toks) + sp()[:rng.randint(0, 1)]


def lines(ls):
    for l in ls:
        check(l)
    return "".join(l + "\n" for l in ls)


hand_ok = [
    "0 + 0", "-0 - 0", "-0 * -5", "000123 + -000123", "-7 / 2", "7 / -2", "-7 / -2", "7 / 2",
    "-7 % 2", "7 % -2", "-7 % -2", "7 % 2", "0 / -5", "-0 % 7", "3 / 5", "-3 / 5", "-3 % 5",
    "9999 + 1", "10000 - 1", "-10000 + 9999", "99999999 * 99999999", "100000000 / 9999",
    "2 ^ 0", "0 ^ 0", "0 ^ 5", "-1 ^ 9999", "-1 ^ 0009998", "1 ^ 9999", "-2 ^ 3", "-2 ^ 64",
    "10 ^ 3999", "2 ^ 9999", "-0 = 0", "007 = 7", "-5 < -4", "-5 > -4", "4 < 4", "4 > 4",
    "100000000000000000000 > 99999999999999999999", "-100000000000000000000 < -99999999999999999999",
    "123456789012345678901234567890 / 1234567890123", "123456789012345678901234567890 % -1234567890123",
    "-99999999999999999999999999999999 % 100000000000000000",
]
hand_err = [
    "", "   ", "1", "1 +", "1 + 2 3", "+ + +", "x x x", "1 x y", "1 / x", "1 / -0", "-0 % 000",
    "+5 + 1", "--5 - 1", "5- * 2", "1.5 + 1", "- + 1", "1 ** 2", "1 // 2", "1 <= 2", "1 == 1",
    "2 ^ -1", "2 ^ 10000", "1 ^ 00010000", "0 ^ -0", "1 ^ 123456789012345678901234567890",
    "-0 ^ 00009999", "4 / 2", "1 +2", "1+ 2", "  3   *   -4  ",
]
big_mul = [f"{num(900, 1000, 0)} * {num(900, 1000, 0)}" for _ in range(40)]
big_div = [f"{num(950, 1000, 0)} {rng.choice('/%')} {num(300, 700, 0)}" for _ in range(30)]
big_div += [f"{num(990, 1000, 0)} {rng.choice('/%')} {num(1, 8, 0)}" for _ in range(10)]
big_mix = []
for _ in range(30):
    a = digits(1000)
    b = a[:-1] + rng.choice("0123456789")
    sa, sb = rng.choice(["", "-"]), rng.choice(["", "-"])
    big_mix.append(f"{sa}{a} {rng.choice('<=>+-')} {sb}{b}")
powers = [f"{num(1, 3, 0)} ^ {rng.randint(0, 1300)}" for _ in range(20)]
powers += [f"{rng.choice(['-', ''])}{digits(k)} ^ {4000 // k}" for k in (5, 13, 40, 100)]

tests = [
    "",
    lines(hand_ok),
    lines(hand_err),
    lines([expr(1, 12) for _ in range(300)]),
    lines([spaced(expr(1, 40) if rng.random() < 0.7 else broken(1, 40)) for _ in range(1000)]),
    lines(big_mul),
    lines(big_div),
    lines(powers),
    lines(big_mix + [broken(500, 1000) for _ in range(20)]),
    lines([spaced(expr(1, 25) if rng.random() < 0.8 else broken(1, 25)) for _ in range(4000)]),
]
emit(__file__, tests)
