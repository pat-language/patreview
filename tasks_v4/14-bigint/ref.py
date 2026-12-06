"""Arbitrary-precision integer calculator.

The arithmetic is done on lists of base-10000 limbs (least significant first) rather
than with Python's built-in integers, as a language without big integers would do it.
A number is a pair (neg, mag): mag is a limb list without high zero limbs ([] is zero),
and neg is False for zero.
"""
import re
import sys

BASE = 10000
WIDTH = 4
NUMBER = re.compile(r"-?[0-9]+")
OPS = ("+", "-", "*", "/", "%", "^", "<", "=", ">")


class Error(Exception):
    pass


def trim(mag):
    while mag and mag[-1] == 0:
        mag.pop()
    return mag


def parse(tok):
    neg = tok.startswith("-")
    digits = tok.lstrip("-")
    mag = []
    for end in range(len(digits), 0, -WIDTH):
        mag.append(int(digits[max(0, end - WIDTH):end]))
    mag = trim(mag)
    return (neg and bool(mag), mag)


def fmt(num):
    neg, mag = num
    if not mag:
        return "0"
    s = str(mag[-1]) + "".join(str(limb).zfill(WIDTH) for limb in reversed(mag[:-1]))
    return "-" + s if neg else s


def cmp_mag(a, b):
    if len(a) != len(b):
        return -1 if len(a) < len(b) else 1
    for x, y in zip(reversed(a), reversed(b)):
        if x != y:
            return -1 if x < y else 1
    return 0


def add_mag(a, b):
    out, carry = [], 0
    for i in range(max(len(a), len(b))):
        s = (a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) + carry
        out.append(s % BASE)
        carry = s // BASE
    if carry:
        out.append(carry)
    return out


def sub_mag(a, b):
    """a - b for |a| >= |b|."""
    out, borrow = [], 0
    for i in range(len(a)):
        s = a[i] - (b[i] if i < len(b) else 0) - borrow
        borrow = 1 if s < 0 else 0
        out.append(s + BASE if s < 0 else s)
    return trim(out)


def mul_small(a, k):
    out, carry = [], 0
    for x in a:
        p = x * k + carry
        out.append(p % BASE)
        carry = p // BASE
    while carry:
        out.append(carry % BASE)
        carry //= BASE
    return trim(out)


def mul_mag(a, b):
    if not a or not b:
        return []
    out = [0] * (len(a) + len(b))
    for i, x in enumerate(a):
        carry = 0
        for j, y in enumerate(b):
            p = out[i + j] + x * y + carry
            out[i + j] = p % BASE
            carry = p // BASE
        k = i + len(b)
        while carry:
            p = out[k] + carry
            out[k] = p % BASE
            carry = p // BASE
            k += 1
    return trim(out)


def divmod_mag(a, b):
    """Quotient and remainder of magnitudes, b nonzero (schoolbook long division)."""
    if len(b) == 1:
        q, rem = [0] * len(a), 0
        for i in range(len(a) - 1, -1, -1):
            cur = rem * BASE + a[i]
            q[i], rem = divmod(cur, b[0])
        return trim(q), trim([rem])
    n = len(b)
    top = b[-1] * BASE + b[-2]
    q, rem = [0] * len(a), []
    for i in range(len(a) - 1, -1, -1):
        rem = trim([a[i]] + rem)
        if len(rem) < n:
            continue
        lead = rem[-1] * BASE + rem[-2] if len(rem) == n else (rem[-1] * BASE + rem[-2]) * BASE + rem[-3]
        # lead // top never underestimates the quotient limb and is at most 2 too high.
        d = min(lead // top, BASE - 1)
        prod = mul_small(b, d)
        while cmp_mag(prod, rem) > 0:
            prod = sub_mag(prod, b)
            d -= 1
        rem = sub_mag(rem, prod)
        q[i] = d
    return trim(q), rem


def add(x, y):
    (xn, xm), (yn, ym) = x, y
    if xn == yn:
        return (xn, add_mag(xm, ym))
    c = cmp_mag(xm, ym)
    if c == 0:
        return (False, [])
    return (xn, sub_mag(xm, ym)) if c > 0 else (yn, sub_mag(ym, xm))


def neg(x):
    return (not x[0] and bool(x[1]), x[1])


def make(negative, mag):
    return (negative and bool(mag), mag)


def compare(x, y):
    d = add(x, neg(y))
    return 0 if not d[1] else (-1 if d[0] else 1)


def power(x, e):
    result, base = (False, [1]), x
    while e:
        if e & 1:
            result = make(result[0] != base[0], mul_mag(result[1], base[1]))
        e >>= 1
        if e:
            base = make(False, mul_mag(base[1], base[1]))
    return result


def evaluate(toks):
    if len(toks) != 3:
        raise Error(f"expected 3 tokens, found {len(toks)}")
    a, op, b = toks
    if not NUMBER.fullmatch(a):
        raise Error(f"bad number {a}")
    if op not in OPS:
        raise Error(f"bad operator {op}")
    if not NUMBER.fullmatch(b):
        raise Error(f"bad number {b}")
    x, y = parse(a), parse(b)
    if op in "/%" and not y[1]:
        raise Error("division by zero")
    if op == "^" and (y[0] or len(y[1]) > 1):
        raise Error("bad exponent")
    if op == "+":
        return fmt(add(x, y))
    if op == "-":
        return fmt(add(x, neg(y)))
    if op == "*":
        return fmt(make(x[0] != y[0], mul_mag(x[1], y[1])))
    if op in "/%":
        q, r = divmod_mag(x[1], y[1])
        return fmt(make(x[0] != y[0], q) if op == "/" else make(x[0], r))
    if op == "^":
        # A negative base keeps its sign for an odd exponent: track it separately.
        e = y[1][0] if y[1] else 0
        r = power((False, x[1]), e)
        return fmt(make(x[0] and e % 2 == 1, r[1]))
    c = compare(x, y)
    return "true" if (c < 0, c == 0, c > 0)["<=>".index(op)] else "false"


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    out = []
    failed = False
    for line in lines:
        toks = [t for t in line.split(" ") if t]
        if not toks:
            continue
        try:
            out.append(evaluate(toks))
        except Error as e:
            failed = True
            out.append(f"error: {e}")
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(1 if failed else 0)


main()
