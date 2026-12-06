```pat
"""Arbitrary-precision integer calculator: one binary operation per stdin line."""

BASE = 10000

class Big:
    """A signed big integer, little-endian base 10000 limbs.

    neg: true for a negative value (never for zero).
    mag: the magnitude limbs, no leading zero limbs; empty for zero.
    """
    neg: bool
    mag: list[int]

def trim(xs: var list[int]):
    """Drop zero limbs at the high end.

    xs: the limbs.
    """
    while len(xs) > 0 and xs[len(xs) - 1] == 0:
        xs.pop()

def make(neg: bool, m: own list[int]) -> Big:
    """Build a normalized Big.

    neg: the sign wanted.
    m: the magnitude, taken over.
    returns: the value, with zero never negative.
    """
    n = neg and len(m) > 0
    return Big(n, move m)

def mag_cmp(a: list[int], b: list[int]) -> int:
    """Compare two magnitudes.

    a: the first.
    b: the second.
    returns: -1, 0 or 1.
    """
    if len(a) != len(b):
        return -1 if len(a) < len(b) else 1
    for i in range(len(a) - 1, -1, -1):
        if a[i] != b[i]:
            return -1 if a[i] < b[i] else 1
    return 0

def mag_add(a: list[int], b: list[int]) -> list[int]:
    """Add two magnitudes.

    a: the first.
    b: the second.
    returns: the sum.
    """
    var res: list[int] = []
    var carry = 0
    n = max(len(a), len(b))
    for i in range(n):
        x = a[i] if i < len(a) else 0
        y = b[i] if i < len(b) else 0
        s = carry + x + y
        res.append(s % BASE)
        carry = s / BASE
    if carry > 0:
        res.append(carry)
    return res

def mag_sub(a: list[int], b: list[int]) -> list[int]:
    """Subtract magnitudes, a >= b.

    a: the larger.
    b: the smaller.
    returns: a minus b.
    """
    var res: list[int] = []
    var borrow = 0
    for i in range(len(a)):
        y = b[i] if i < len(b) else 0
        var d = a[i] - borrow - y
        if d < 0:
            d += BASE
            borrow = 1
        else:
            borrow = 0
        res.append(d)
    trim(res)
    return res

def mag_mul(a: list[int], b: list[int]) -> list[int]:
    """Multiply two magnitudes.

    a: the first.
    b: the second.
    returns: the product.
    """
    if len(a) == 0 or len(b) == 0:
        return []
    la = len(a)
    lb = len(b)
    var res = [0 for _ in range(la + lb)]
    for i in range(la):
        var carry = 0
        for j in range(lb):
            cur = res[i + j] + a[i] * b[j] + carry
            res[i + j] = cur % BASE
            carry = cur / BASE
        res[i + lb] = carry
    trim(res)
    return res

def mag_mul_small(a: list[int], m: int) -> list[int]:
    """Multiply a magnitude by a small number.

    a: the magnitude.
    m: a value below the base.
    returns: the product.
    """
    var res: list[int] = []
    var carry = 0
    for i in range(len(a)):
        cur = a[i] * m + carry
        res.append(cur % BASE)
        carry = cur / BASE
    if carry > 0:
        res.append(carry)
    trim(res)
    return res

def mag_div(a: list[int], b: list[int]) -> list[int]:
    """Divide magnitudes, truncating.

    a: the dividend.
    b: the divisor, non-zero.
    returns: the quotient.
    """
    if mag_cmp(a, b) < 0:
        return []
    var q = [0 for _ in range(len(a))]
    var rem: list[int] = []
    for i in range(len(a) - 1, -1, -1):
        var nr: list[int] = [a[i]]
        nr.extend(move rem)
        trim(nr)
        rem = move nr
        if mag_cmp(rem, b) < 0:
            continue
        var lo = 0
        var hi = BASE - 1
        while lo < hi:
            mid = (lo + hi + 1) / 2
            if mag_cmp(mag_mul_small(b, mid), rem) <= 0:
                lo = mid
            else:
                hi = mid - 1
        q[i] = lo
        if lo > 0:
            rem = mag_sub(rem, mag_mul_small(b, lo))
    trim(q)
    return q

def is_num(s: str) -> bool:
    """Whether a token is a number.

    s: the token.
    returns: true for an optional minus and one or more digits.
    """
    start = 1 if len(s) > 0 and s[0] == '-' else 0
    if len(s) == start:
        return false
    for i in range(start, len(s)):
        c = s[i]
        if c < '0' or c > '9':
            return false
    return true

def parse_big(s: str) -> Big:
    """Parse a valid number token.

    s: the token.
    returns: its value.
    """
    n = len(s)
    neg = s[0] == '-'
    start = 1 if neg else 0
    var k = start
    while k < n and s[k] == '0':
        k += 1
    var limbs: list[int] = []
    var i = n
    while i > k:
        lo = max(i - 4, k)
        var v = 0
        for j in range(lo, i):
            v = v * 10 + int(s[j]) - 48
        limbs.append(v)
        i = lo
    return make(neg, move limbs)

def to_str(x: Big) -> str:
    """Render a value in canonical decimal.

    x: the value.
    returns: the text.
    """
    if len(x.mag) == 0:
        return "0"
    top = len(x.mag) - 1
    var out = "-" if x.neg else ""
    out += f"{x.mag[top]}"
    for i in range(top - 1, -1, -1):
        out += f"{x.mag[i]:04d}"
    return out

def add_signed(an: bool, am: list[int], bn: bool, bm: list[int]) -> Big:
    """Signed addition.

    an: sign of the first.
    am: magnitude of the first.
    bn: sign of the second.
    bm: magnitude of the second.
    returns: the sum.
    """
    if an == bn:
        return make(an, mag_add(am, bm))
    c = mag_cmp(am, bm)
    if c == 0:
        return make(false, [])
    if c > 0:
        return make(an, mag_sub(am, bm))
    return make(bn, mag_sub(bm, am))

def cmp_big(a: Big, b: Big) -> int:
    """Compare two values.

    a: the first.
    b: the second.
    returns: -1, 0 or 1.
    """
    if a.neg != b.neg:
        return -1 if a.neg else 1
    c = mag_cmp(a.mag, b.mag)
    return -c if a.neg else c

def evaluate(a: Big, op: str, b: Big) -> str:
    """Evaluate one operation.

    a: the left value.
    op: the operator.
    b: the right value.
    returns: the result text, or an error line.
    """
    if (op == "/" or op == "%") and len(b.mag) == 0:
        return "error: division by zero"
    if op == "^" and (b.neg or len(b.mag) > 1):
        return "error: bad exponent"
    if op == "+":
        return to_str(add_signed(a.neg, a.mag, b.neg, b.mag))
    if op == "-":
        return to_str(add_signed(a.neg, a.mag, not b.neg, b.mag))
    if op == "*":
        return to_str(make(a.neg != b.neg, mag_mul(a.mag, b.mag)))
    if op == "/":
        return to_str(make(a.neg != b.neg, mag_div(a.mag, b.mag)))
    if op == "%":
        q = mag_div(a.mag, b.mag)
        r = mag_sub(a.mag, mag_mul(b.mag, q))
        return to_str(make(a.neg, move r))
    if op == "^":
        var e = b.mag[0] if len(b.mag) == 1 else 0
        neg = a.neg and e % 2 == 1
        var result: list[int] = [1]
        var base = a.mag.clone()
        while e > 0:
            if e % 2 == 1:
                result = mag_mul(result, base)
            e = e / 2
            if e > 0:
                base = mag_mul(base, base)
        return to_str(make(neg, move result))
    c = cmp_big(a, b)
    if op == "<":
        return "true" if c < 0 else "false"
    if op == "=":
        return "true" if c == 0 else "false"
    return "true" if c > 0 else "false"

def main() throws IoError:
    """Read the expressions on stdin and print each result.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    ops = ["+", "-", "*", "/", "%", "^", "<", "=", ">"]
    var failed = false
    for line in lines:
        toks = [w for w in line.split(" ") if w != ""]
        if len(toks) == 0:
            continue
        var out = ""
        if len(toks) != 3:
            out = f"error: expected 3 tokens, found {len(toks)}"
        elif not is_num(toks[0]):
            out = f"error: bad number {toks[0]}"
        elif not ops.contains(toks[1]):
            out = f"error: bad operator {toks[1]}"
        elif not is_num(toks[2]):
            out = f"error: bad number {toks[2]}"
        else:
            a = parse_big(toks[0])
            b = parse_big(toks[2])
            out = evaluate(a, toks[1], b)
        if out.starts_with("error"):
            failed = true
        print(out)
    if failed:
        exit(1)
```