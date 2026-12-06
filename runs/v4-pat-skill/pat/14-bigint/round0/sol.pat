"""Arbitrary-precision integer calculator reading expressions from stdin."""

BASE = 10000

def trim(x: var list[int]):
    """Drop high zero limbs.

    x: the magnitude, little-endian.
    """
    while len(x) > 0 and x[len(x) - 1] == 0:
        x.pop()

def from_digits(s: str) -> list[int]:
    """Parse unsigned digits.

    s: decimal digits.
    returns: the magnitude.
    """
    var out: list[int] = []
    var end = len(s)
    while end > 0:
        start = max(end - 4, 0)
        out.append(s[start:end].parse_int().unwrap())
        end = start
    trim(out)
    return out

def to_str(a: list[int]) -> str:
    """Format a magnitude.

    a: the magnitude.
    returns: decimal text.
    """
    if len(a) == 0:
        return "0"
    var out = str(a[len(a) - 1])
    var i = len(a) - 2
    while i >= 0:
        out += f"{a[i]:04d}"
        i -= 1
    return out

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
    var out: list[int] = []
    var carry = 0
    var i = 0
    while i < max(len(a), len(b)) or carry > 0:
        var s = carry
        if i < len(a):
            s += a[i]
        if i < len(b):
            s += b[i]
        out.append(s % BASE)
        carry = s / BASE
        i += 1
    return out

def sub_mag(a: list[int], b: list[int]) -> list[int]:
    """Subtract magnitudes, a >= b.

    a: larger.
    b: smaller.
    returns: the difference.
    """
    var out: list[int] = []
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
        out.append(d)
    trim(out)
    return out

def mul_small(a: list[int], m: int) -> list[int]:
    """Multiply by a small number.

    a: magnitude.
    m: 0 <= m < BASE.
    returns: the product.
    """
    var out: list[int] = []
    if m == 0:
        return out
    var carry = 0
    for x in a:
        v = x * m + carry
        out.append(v % BASE)
        carry = v / BASE
    if carry > 0:
        out.append(carry)
    return out

def mul_mag(a: list[int], b: list[int]) -> list[int]:
    """Multiply magnitudes.

    a: first.
    b: second.
    returns: the product.
    """
    if len(a) == 0 or len(b) == 0:
        return []
    var out = [0 for _ in range(len(a) + len(b) + 1)]
    for i in range(len(a)):
        var carry = 0
        for j in range(len(b)):
            v = out[i + j] + a[i] * b[j] + carry
            out[i + j] = v % BASE
            carry = v / BASE
        var k = i + len(b)
        while carry > 0:
            v = out[k] + carry
            out[k] = v % BASE
            carry = v / BASE
            k += 1
    trim(out)
    return out

def divmod_mag(a: list[int], b: list[int]) -> (list[int], list[int]):
    """Divide magnitudes, b nonzero.

    a: dividend.
    b: divisor.
    returns: quotient and remainder.
    """
    var q = [0 for _ in range(len(a))]
    var r: list[int] = []
    var i = len(a) - 1
    while i >= 0:
        var nr = [a[i]]
        nr.extend(r.clone())
        trim(nr)
        r = nr.clone()
        var lo = 0
        var hi = BASE - 1
        while lo < hi:
            mid = (lo + hi + 1) / 2
            if cmp_mag(mul_small(b, mid), r) <= 0:
                lo = mid
            else:
                hi = mid - 1
        if lo > 0:
            r = sub_mag(r, mul_small(b, lo))
        q[i] = lo
        i -= 1
    trim(q)
    return (q, r)

def pow_mag(a: list[int], e: int) -> list[int]:
    """Raise to a power.

    a: base magnitude.
    e: exponent, >= 0.
    returns: the power.
    """
    var result = [1]
    var base = a.clone()
    var n = e
    while n > 0:
        if n % 2 == 1:
            result = mul_mag(result, base)
        n = n / 2
        if n > 0:
            base = mul_mag(base, base)
    return result

def is_number(t: str) -> bool:
    """Check number syntax.

    t: token.
    returns: whether it is a number.
    """
    var start = 0
    if len(t) > 0 and t[0] == '-':
        start = 1
    if len(t) <= start:
        return false
    for i in range(start, len(t)):
        if t[i] < '0' or t[i] > '9':
            return false
    return true

def signed(neg: bool, m: list[int]) -> str:
    """Format a signed value.

    neg: sign flag.
    m: magnitude.
    returns: canonical text.
    """
    if len(m) == 0:
        return "0"
    s = to_str(m)
    return "-" + s if neg else s

def add_signed(an: bool, a: list[int], bn: bool, b: list[int]) -> str:
    """Signed addition.

    an: a negative.
    a: magnitude of a.
    bn: b negative.
    b: magnitude of b.
    returns: result text.
    """
    if an == bn:
        return signed(an, add_mag(a, b))
    c = cmp_mag(a, b)
    if c == 0:
        return "0"
    if c > 0:
        return signed(an, sub_mag(a, b))
    return signed(bn, sub_mag(b, a))

def evaluate(line: str) -> (str, bool):
    """Evaluate one line.

    line: the input line.
    returns: output text (empty to ignore) and whether it is an error.
    """
    toks = [w for w in line.split(" ") if w != ""]
    if len(toks) == 0:
        return ("", false)
    if len(toks) != 3:
        return (f"error: expected 3 tokens, found {len(toks)}", true)
    ta = toks[0]
    op = toks[1]
    tb = toks[2]
    if not is_number(ta):
        return (f"error: bad number {ta}", true)
    if op not in ["+", "-", "*", "/", "%", "^", "<", "=", ">"]:
        return (f"error: bad operator {op}", true)
    if not is_number(tb):
        return (f"error: bad number {tb}", true)
    var an = ta[0] == '-'
    var bn = tb[0] == '-'
    a = from_digits(ta[1:] if an else ta)
    b = from_digits(tb[1:] if bn else tb)
    if len(a) == 0:
        an = false
    if len(b) == 0:
        bn = false
    if (op == "/" or op == "%") and len(b) == 0:
        return ("error: division by zero", true)
    if op == "+":
        return (add_signed(an, a, bn, b), false)
    if op == "-":
        return (add_signed(an, a, not bn, b), false)
    if op == "*":
        return (signed(an != bn, mul_mag(a, b)), false)
    if op == "/":
        qr = divmod_mag(a, b)
        return (signed(an != bn, qr[0]), false)
    if op == "%":
        qr = divmod_mag(a, b)
        return (signed(an, qr[1]), false)
    if op == "^":
        if bn or len(b) > 1 or (len(b) == 1 and b[0] > 9999):
            return ("error: bad exponent", true)
        var e = 0
        if len(b) == 1:
            e = b[0]
        odd = e % 2 == 1
        return (signed(an and odd, pow_mag(a, e)), false)
    var c = 0
    if an != bn:
        c = -1 if an else 1
    else:
        c = cmp_mag(a, b)
        if an:
            c = -c
    if op == "<":
        return ("true" if c < 0 else "false", false)
    if op == "=":
        return ("true" if c == 0 else "false", false)
    return ("true" if c > 0 else "false", false)

def main() throws IoError:
    """Read stdin and print each result.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var failed = false
    for line in lines:
        r = evaluate(line)
        if r[1]:
            failed = true
        if r[0] != "" or r[1]:
            print(r[0])
    if failed:
        exit(1)
