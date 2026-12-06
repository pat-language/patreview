```pat
"""Streaming mean and variance per key."""

def valid_key(k: str) -> bool:
    """Check a key.

    k: the token.
    returns: true when it is one or more of A-Z a-z 0-9 _.
    """
    if len(k) == 0:
        return false
    for c in k:
        var ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z')
        ok = ok or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def valid_val(v: str) -> bool:
    """Check an integer token.

    v: the token.
    returns: true when it is an optional minus and 1 to 7 digits.
    """
    var start = 0
    if len(v) > 0 and v[0] == '-':
        start = 1
    var nd = len(v) - start
    if nd < 1 or nd > 7:
        return false
    for i in range(start, len(v)):
        var c = v[i]
        if not (c >= '0' and c <= '9'):
            return false
    return true

def fmt4(x: float) -> str:
    """Format a float with 4 decimals.

    x: the number.
    returns: the text.
    """
    var r = round(x * 10000.0)
    var neg = r < 0
    if neg:
        r = -r
    var ip = r / 10000
    var fr = r % 10000
    var s = f"{fr}"
    while len(s) < 4:
        s = "0" + s
    var out = f"{ip}.{s}"
    if neg:
        out = "-" + out
    return out

def get0(d: dict[str, int], k: str) -> int:
    """Look up a count.

    d: the dict.
    k: the key.
    returns: its value or 0.
    """
    match d.get(k):
        case Some(v):
            return v
        case None:
            return 0

def stat_line(k: str, n: int, s: int, sq: int) -> str:
    """Build a statistics line.

    k: the key.
    n: the count.
    s: the sum.
    sq: the sum of squares.
    returns: the line.
    """
    if n == 0:
        return k + "\t0\tNA\tNA"
    var mean = fmt4(float(s) / float(n))
    if n == 1:
        return f"{k}\t1\t{mean}\tNA"
    var num = n * sq - s * s
    var v = float(num) / float(n * (n - 1))
    return f"{k}\t{n}\t{mean}\t{fmt4(v)}"

def main():
    """Read the stream, answer queries, print the summary."""
    var text = read_file("/dev/stdin").unwrap()
    var ns: dict[str, int] = {}
    var ss: dict[str, int] = {}
    var qs: dict[str, int] = {}
    var bad = 0
    for line in text.split("\n"):
        var toks = [p for p in line.split(" ") if len(p) > 0]
        if len(toks) == 0:
            continue
        if len(toks) == 2 and toks[0] == "?" and valid_key(toks[1]):
            var k = toks[1]
            print(stat_line(k, get0(ns, k), get0(ss, k), get0(qs, k)))
        elif len(toks) == 2 and valid_key(toks[0]) and valid_val(toks[1]):
            var k = toks[0]
            var x = toks[1].parse_int().unwrap()
            var n0 = get0(ns, k)
            var s0 = get0(ss, k)
            var q0 = get0(qs, k)
            ns.set(k.clone(), n0 + 1)
            ss.set(k.clone(), s0 + x)
            qs.set(k.clone(), q0 + x * x)
        else:
            bad += 1
            eprint("malformed line")
    print("== final")
    for k in sorted(ns.keys()):
        print(stat_line(k, get0(ns, k), get0(ss, k), get0(qs, k)))
    print(f"malformed {bad}")
```