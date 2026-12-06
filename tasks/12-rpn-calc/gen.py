import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1212)
LIM = 2 ** 62
BADTOK = ["+5", "--5", "1.5", "x", "DUP", "**", "1e3", "abc", "5-", "//", "0x10"]


def tdiv(a, b):
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def apply(op, a, b):
    if op == "+": return a + b
    if op == "-": return a - b
    if op == "*": return a * b
    if op == "/": return tdiv(a, b)
    return a - b * tdiv(a, b)


def binop(op, st, toks):
    """Pop b and a, push a op b; falls back to a safe operator to stay well inside 64 bits."""
    b, a = st.pop(), st.pop()
    if op in "/%" and b == 0:
        op = "+"
    v = apply(op, a, b)
    if abs(v) >= LIM:
        op = "/" if b != 0 else "+"
        v = apply(op, a, b)
    st.append(v)
    toks.append(op)


def overflows(line):
    """True when evaluating the line, up to its first error, leaves 64 bits (the statement's promise)."""
    st = []
    for t in line.split():
        if t.lstrip("-").isdigit() and t.count("-") <= 1 and not t.startswith("--"):
            st.append(int(t))
        elif t in ("+", "-", "*", "/", "%"):
            if len(st) < 2:
                return False
            b, a = st.pop(), st.pop()
            if t in "/%" and b == 0:
                return False
            v = apply(t, a, b)
            if not -2 ** 63 <= v < 2 ** 63:
                return True
            st.append(v)
        elif t == "dup":
            if not st:
                return False
            st.append(st[-1])
        elif t == "swap":
            if len(st) < 2:
                return False
            st[-1], st[-2] = st[-2], st[-1]
        elif t == "drop":
            if not st:
                return False
            st.pop()
        else:
            return False
    return False


def expr(nops, allow_err):
    """A random expression within 64 bits (drawn again until it is)."""
    while True:
        line = expr1(nops, allow_err)
        if not overflows(line):
            return line


def expr1(nops, allow_err):
    """Random valid expression, then optionally one injected error."""
    toks, st = [], []
    for _ in range(nops):
        if len(st) < 2 or rng.random() < 0.35:
            v = rng.choice([rng.randint(-20, 20), rng.randint(-10**6, 10**6)])
            toks.append(str(v))
            st.append(v)
            continue
        op = rng.choice(["+", "-", "*", "/", "%", "+", "-", "*", "dup", "swap", "drop"])
        if op == "dup":
            st.append(st[-1]); toks.append(op)
        elif op == "swap":
            st[-1], st[-2] = st[-2], st[-1]; toks.append(op)
        elif op == "drop":
            st.pop(); toks.append(op)
        else:
            binop(op, st, toks)
    while len(st) > 1:
        binop("+", st, toks)
    if allow_err:
        r = rng.random()
        if r < 0.2:
            toks.insert(rng.randint(0, len(toks)), rng.choice(BADTOK))
        elif r < 0.35:
            toks.insert(rng.randint(0, len(toks)), rng.choice(["+", "swap", "drop", "dup", "*"]))
        elif r < 0.5:
            toks += ["0", rng.choice(["/", "%"])]
        elif r < 0.6:
            toks.append(str(rng.randint(-5, 5)))
    sep = lambda: " " * rng.choice([1, 1, 1, 2, 3])
    return sep()[:rng.randint(0, 1)] + "".join(t + sep() for t in toks[:-1]) + (toks[-1] if toks else "")


def lines(ls):
    return "".join(l + "\n" for l in ls)


tests = [
    "",
    lines(["42"]),
    lines(["", "   ", "-0", "007 -007 +"]),
    lines(["7 2 /", "-7 2 /", "7 -2 /", "-7 -2 /", "7 2 %", "-7 2 %", "7 -2 %", "-7 -2 %", "0 5 /", "0 -5 %"]),
    lines(["1 0 %", "0 0 /", "5 swap", "dup", "drop", "1 drop drop", "x 1 0 /", "1 0 / x", "1 2 3 + bad", "+ x"]),
    lines([expr(rng.randint(1, 8), True) for _ in range(40)]),
    lines([expr(rng.randint(1, 20), False) for _ in range(200)]),
    lines([expr(rng.randint(1, 30), True) for _ in range(500)]),
    lines([expr(rng.randint(1, 60), True) for _ in range(5000)]),
    lines([expr(rng.randint(100, 400), False) for _ in range(800)]),
]
emit(__file__, tests)
