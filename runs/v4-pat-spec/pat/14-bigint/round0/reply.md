```pat
"""Arbitrary-precision integer calculator."""

from std.fs import read_file

BASE: int = 10000

class Num:
    """A signed number.

    neg: whether it is negative.
    mag: little-endian base 10000 magnitude, no trailing zeros.
    """
    neg: bool
    mag: list[int]

def trim(a: var list[int]):
    """Drop high zero limbs."""
    while len(a) > 0 and a[len(a) - 1] == 0:
        a.pop()

def parse_mag(digits: str) -> list[int]:
    """Parse decimal digits to a magnitude.

    digits: the digits.
    returns: the limbs.
    """
    var r: list[int] = []
    var i = len(digits)
    while i > 0:
        lo = max(0, i - 4)
        var v = 0
        for j in range(lo, i):
            v = v * 10 + int(digits.byte(j)) - 48
        r.append(v)
        i = lo
    trim(r)
    return r

def cmp_mag(a: list[int], b: list[int]) -> int:
    """Compare magnitudes.

    a: first.
    b: second.
    returns: -1, 0 or 1.
    """
    if len(a) != len(b):
        return -1 if len(a) < len(b) else 1
    var i = len(a) - 1
    while i >= 0:
        if a[i] != b[i]:
            return -1 if a[i] < b[i] else 1
        i -= 1
    return 0

def add_mag(a: list[int], b: list[int]) -> list[int]:
    """Add magnitudes.

    a: first.
    b: second.
    returns: the sum.
    """
    var r: list[int] = []
    var carry = 0
    n = max(len(a), len(b))
    for i in range(n):
        var s = carry
        if i < len(a):
            s += a[i]
        if i < len(b):
            s += b[i]
        r.append(s % BASE)
        carry = s / BASE
    if carry > 0:
        r.append(carry)
    return r

def sub_mag(a: list[int], b: list[int]) -> list[int]:
    """Subtract magnitudes, a >= b.

    a: the larger.
    b: the smaller.
    returns: the difference.
    """
    var r: list[int] = []
    var borrow = 0
    for i in range(len(a)):
        var d = a[i] - borrow
        if i < len(b):
            d -= b[i]
        if d < 0:
            d += BASE
            borrow = 1
        else:
            borrow = 0
        r.append(d)
    trim(r)
    return r

def mul_mag(a: list[int], b: list[int]) -> list[int]:
    """Multiply magnitudes.

    a: first.
    b: second.
    returns: the product.
    """
    var r: list[int] = []
    if len(a) == 0 or len(b) == 0:
        return r
    for k in range(len(a) + len(b)):
        r.append(0)
    for i in range(len(a)):
        var carry = 0
        for j in range(len(b)):
            cur = r[i + j] + a[i] * b[j] + carry
            r[i + j] = cur % BASE
            carry = cur / BASE
        r[i + len(b)] = carry
    trim(r)
    return r

def mul_small(a: list[int], m: int) -> list[int]:
    """Multiply by a small int.

    a: the magnitude.
    m: 0 <= m < BASE.
    returns: the product.
    """
    var r: list[int] = []
    var carry = 0
    for i in range(len(a)):
        cur = a[i] * m + carry
        r.append(cur % BASE)
        carry = cur / BASE
    while carry > 0:
        r.append(carry % BASE)
        carry = carry / BASE
    trim(r)
    return r

def divmod_mag(a: list[int], b: list[int], qout: var list[int]) -> list[int]:
    """Divide magnitudes.

    a: dividend.
    b: nonzero divisor.
    qout: receives the quotient.
    returns: the remainder.
    """
    var rem: list[int] = []
    var qs: list[int] = []
    var idx = len(a) - 1
    while idx >= 0:
        var nr: list[int] = [a[idx]]
        for x in rem:
            nr.append(x)
        trim(nr)
        rem = move nr
        var lo = 0
        if cmp_mag(rem, b) >= 0:
            var hi = BASE - 1
            while lo < hi:
                mid = (lo + hi + 1) / 2
                if cmp_mag(mul_small(b, mid), rem) <= 0:
                    lo = mid
                else:
                    hi = mid - 1
            rem = sub_mag(rem, mul_small(b, lo))
        qs.append(lo)
        idx -= 1
    for i in range(len(qs)):
        qout.append(qs[len(qs) - 1 - i])
    trim(qout)
    return rem

def to_str(neg: bool, mag: list[int]) -> str:
    """Canonical decimal text.

    neg: the sign.
    mag: the magnitude.
    returns: the text.
    """
    n = len(mag)
    if n == 0:
        return "0"
    var s = ""
    if neg:
        s = "-"
    s = s + f"{mag[n - 1]}"
    var i = n - 2
    while i >= 0:
        s = s + f"{mag[i]:04d}"
        i -= 1
    return s

def add_signed(na: bool, a: list[int], nb: bool, b: list[int]) -> str:
    """Signed addition as text.

    na: sign of a.
    a: magnitude.
    nb: sign of b.
    b: magnitude.
    returns: the sum text.
    """
    if na == nb:
        return to_str(na, add_mag(a, b))
    c = cmp_mag(a, b)
    if c == 0:
        return "0"
    if c > 0:
        return to_str(na, sub_mag(a, b))
    return to_str(nb, sub_mag(b, a))

def eval_op(op: str, na: bool, a: list[int], nb: bool, b: list[int]) -> str:
    """Evaluate one valid operation.

    op: the operator.
    na: sign of a.
    a: magnitude.
    nb: sign of b.
    b: magnitude.
    returns: the output text.
    """
    if op == "+":
        return add_signed(na, a, nb, b)
    if op == "-":
        return add_signed(na, a, not nb, b)
    if op == "*":
        return to_str(na != nb, mul_mag(a, b))
    if op == "/" or op == "%":
        var q: list[int] = []
        r = divmod_mag(a, b, q)
        if op == "/":
            return to_str(na != nb, q)
        return to_str(na, r)
    if op == "^":
        var e = 0
        if len(b) > 0:
            e = b[0]
        var res: list[int] = [1]
        var base = a.clone()
        odd = e % 2 == 1
        while e > 0:
            if e % 2 == 1:
                res = mul_mag(res, base)
            e = e / 2
            if e > 0:
                base = mul_mag(base, base)
        return to_str(na and odd, res)
    var c = 0
    if na != nb:
        c = -1 if na else 1
    else:
        c = cmp_mag(a, b)
        if na:
            c = -c
    if op == "<":
        return "true" if c < 0 else "false"
    if op == "=":
        return "true" if c == 0 else "false"
    return "true" if c > 0 else "false"

def is_number(t: str) -> bool:
    """Whether the token is a number.

    t: the token.
    returns: true if valid.
    """
    n = len(t)
    var start = 0
    if n > 0 and int(t.byte(0)) == 45:
        start = 1
    if n <= start:
        return false
    for i in range(start, n):
        c = int(t.byte(i))
        if c < 48 or c > 57:
            return false
    return true

def main() -> int:
    """Read lines, evaluate, print."""
    var failed = false
    text = read_file("/dev/stdin").unwrap_or("")
    for line in text.split("\n"):
        var toks: list[str] = []
        for t in line.split(" "):
            if t != "":
                toks.append(t)
        if len(toks) == 0:
            continue
        if len(toks) != 3:
            print(f"error: expected 3 tokens, found {len(toks)}")
            failed = true
            continue
        ta = toks[0]
        op = toks[1]
        tb = toks[2]
        if not is_number(ta):
            print(f"error: bad number {ta}")
            failed = true
            continue
        if not (len(op) == 1 and "+-*/%^<=>".contains(op)):
            print(f"error: bad operator {op}")
            failed = true
            continue
        if not is_number(tb):
            print(f"error: bad number {tb}")
            failed = true
            continue
        var na = ta.starts_with("-")
        var nb = tb.starts_with("-")
        da = ta.slice(1, len(ta)) if na else ta
        db = tb.slice(1, len(tb)) if nb else tb
        a = parse_mag(da)
        b = parse_mag(db)
        if len(a) == 0:
            na = false
        if len(b) == 0:
            nb = false
        if (op == "/" or op == "%") and len(b) == 0:
            print("error: division by zero")
            failed = true
            continue
        if op == "^" and (nb or len(b) > 1):
            print("error: bad exponent")
            failed = true
            continue
        if op == "^" and len(b) == 1 and b[0] > 9999:
            print("error: bad exponent")
            failed = true
            continue
        print(eval_op(op, na, a, nb, b))
    if failed:
        return 1
    return 0
```