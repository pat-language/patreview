```pat
"""Arbitrary-precision integer calculator reading expressions from stdin."""

def trim(x: var list[int]):
    """Remove high zero digits.

    x: little-endian digits.
    """
    while len(x) > 0 and x[len(x) - 1] == 0:
        x.pop()

def is_num(s: str) -> bool:
    """Tell whether a token is a number.

    s: the token.
    returns: true if it is an optional minus and digits.
    """
    if len(s) == 0:
        return false
    var start = 0
    if s[0] == '-':
        start = 1
    if len(s) <= start:
        return false
    for i in range(start, len(s)):
        c = s[i]
        if c < '0' or c > '9':
            return false
    return true

def mag(s: str) -> list[int]:
    """Magnitude digits of a number token.

    s: a valid number token.
    returns: little-endian digits without high zeros.
    """
    var start = 0
    if s[0] == '-':
        start = 1
    var d: list[int] = []
    for i in range(len(s) - 1, start - 1, -1):
        d.append(int(s[i]) - 48)
    trim(d)
    return d

def cmp_mag(a: list[int], b: list[int]) -> int:
    """Compare magnitudes.

    a: first.
    b: second.
    returns: -1, 0 or 1.
    """
    if len(a) != len(b):
        if len(a) < len(b):
            return -1
        return 1
    for i in range(len(a) - 1, -1, -1):
        if a[i] != b[i]:
            if a[i] < b[i]:
                return -1
            return 1
    return 0

def add_mag(a: list[int], b: list[int]) -> list[int]:
    """Add magnitudes.

    a: first.
    b: second.
    returns: the sum.
    """
    var r: list[int] = []
    var carry = 0
    var n = len(a)
    if len(b) > n:
        n = len(b)
    for i in range(n):
        var s = carry
        if i < len(a):
            s += a[i]
        if i < len(b):
            s += b[i]
        r.append(s % 10)
        carry = s / 10
    if carry > 0:
        r.append(carry)
    return r

def sub_mag(a: list[int], b: list[int]) -> list[int]:
    """Subtract magnitudes, a >= b.

    a: larger.
    b: smaller.
    returns: the difference.
    """
    var r: list[int] = []
    var borrow = 0
    for i in range(len(a)):
        var d = a[i] - borrow
        if i < len(b):
            d -= b[i]
        if d < 0:
            d += 10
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
    if len(a) == 0 or len(b) == 0:
        var z: list[int] = []
        return z
    var r = [0 for _ in range(len(a) + len(b))]
    for i in range(len(a)):
        ai = a[i]
        if ai != 0:
            for j in range(len(b)):
                r[i + j] += ai * b[j]
    var carry = 0
    for k in range(len(r)):
        var v = r[k] + carry
        r[k] = v % 10
        carry = v / 10
    trim(r)
    return r

def div_mag(a: list[int], b: list[int]) -> list[int]:
    """Divide magnitudes, b nonzero.

    a: dividend.
    b: divisor.
    returns: the quotient.
    """
    var q = [0 for _ in range(len(a))]
    var rem: list[int] = []
    for i in range(len(a) - 1, -1, -1):
        var nr = [a[i]]
        nr.extend(rem.clone())
        trim(nr)
        rem = move nr
        var count = 0
        while cmp_mag(rem, b) >= 0:
            rem = sub_mag(rem, b)
            count += 1
        q[i] = count
    trim(q)
    return q

def render(neg: bool, m: list[int]) -> str:
    """Format a signed value.

    neg: sign flag.
    m: magnitude.
    returns: canonical decimal text.
    """
    if len(m) == 0:
        return "0"
    var out = ""
    if neg:
        out = "-"
    for i in range(len(m) - 1, -1, -1):
        out += str(m[i])
    return out

def add_signed(na: bool, a: list[int], nb: bool, b: list[int]) -> str:
    """Signed addition.

    na: sign of a.
    a: magnitude of a.
    nb: sign of b.
    b: magnitude of b.
    returns: the rendered sum.
    """
    if na == nb:
        return render(na, add_mag(a, b))
    c = cmp_mag(a, b)
    if c == 0:
        return "0"
    if c > 0:
        return render(na, sub_mag(a, b))
    return render(nb, sub_mag(b, a))

def evaluate(a: str, op: str, b: str) -> str:
    """Evaluate one validated-or-not expression.

    a: first token.
    op: operator token.
    b: second token.
    returns: output text, starting with error: on failure.
    """
    if not is_num(a):
        return f"error: bad number {a}"
    ops = ["+", "-", "*", "/", "%", "^", "<", "=", ">"]
    if not (op in ops):
        return f"error: bad operator {op}"
    if not is_num(b):
        return f"error: bad number {b}"
    ma = mag(a)
    mb = mag(b)
    na = a[0] == '-' and len(ma) > 0
    nb = b[0] == '-' and len(mb) > 0
    if (op == "/" or op == "%") and len(mb) == 0:
        return "error: division by zero"
    if op == "^":
        if nb or len(mb) > 4:
            return "error: bad exponent"
        var e = 0
        for i in range(len(mb) - 1, -1, -1):
            e = e * 10 + mb[i]
        if e > 9999:
            return "error: bad exponent"
        var result = [1]
        var base = ma.clone()
        var neg = false
        if na and e % 2 == 1:
            neg = true
        while e > 0:
            if e % 2 == 1:
                result = mul_mag(result, base)
            e = e / 2
            if e > 0:
                base = mul_mag(base, base)
        return render(neg, result)
    if op == "+":
        return add_signed(na, ma, nb, mb)
    if op == "-":
        return add_signed(na, ma, not nb, mb)
    if op == "*":
        return render(na != nb, mul_mag(ma, mb))
    if op == "/":
        return render(na != nb, div_mag(ma, mb))
    if op == "%":
        q = div_mag(ma, mb)
        r = sub_mag(ma, mul_mag(mb, q))
        return render(na, r)
    var c = 0
    if na != nb:
        if na:
            c = -1
        else:
            c = 1
    else:
        c = cmp_mag(ma, mb)
        if na:
            c = -c
    if op == "<":
        if c < 0:
            return "true"
        return "false"
    if op == ">":
        if c > 0:
            return "true"
        return "false"
    if c == 0:
        return "true"
    return "false"

def main() throws IoError:
    """Read stdin and evaluate each line."""
    lines = open("/dev/stdin", "r")?.lines()?
    var code = 0
    for line in lines:
        toks = [w for w in line.split(" ") if w != ""]
        if len(toks) == 0:
            continue
        if len(toks) != 3:
            print(f"error: expected 3 tokens, found {len(toks)}")
            code = 1
            continue
        res = evaluate(toks[0], toks[1], toks[2])
        if res.starts_with("error"):
            code = 1
        print(res)
    if code != 0:
        exit(code)
```