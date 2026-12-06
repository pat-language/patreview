```pat
"""Streaming mean and variance per key."""

def valid_key(s: str) -> bool:
    """Tell whether a token is a valid key.

    s: the token.
    returns: true if it is one or more of A-Z a-z 0-9 _.
    """
    if s.byte_len() == 0:
        return false
    for i in range(s.byte_len()):
        c = int(s.byte(i))
        ok = (c >= 48 and c <= 57) or (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or c == 95
        if not ok:
            return false
    return true

def valid_val(s: str) -> bool:
    """Tell whether a token is an integer of 1 to 7 digits with optional minus.

    s: the token.
    returns: true if valid.
    """
    var start = 0
    if s.byte_len() > 0 and int(s.byte(0)) == 45:
        start = 1
    var digits = s.byte_len() - start
    if digits < 1 or digits > 7:
        return false
    for i in range(start, s.byte_len()):
        c = int(s.byte(i))
        if c < 48 or c > 57:
            return false
    return true

def fmt4(x: float) -> str:
    """Format a float with exactly 4 decimals.

    x: the number.
    returns: the text.
    """
    var a = round(x * 10000.0)
    var neg = a < 0
    if neg:
        a = -a
    var fs = str(a % 10000)
    while len(fs) < 4:
        fs = "0" + fs
    var r = str(a / 10000) + "." + fs
    if neg:
        r = "-" + r
    return r

def stat_line(k: str, ns: dict[str, int], ss: dict[str, int], qs: dict[str, int]) -> str:
    """Build the statistics line of a key.

    k: the key.
    ns: counts.
    ss: sums.
    qs: sums of squares.
    returns: the line.
    """
    n = ns.get(k).unwrap_or(0)
    if n == 0:
        return k + "\t0\tNA\tNA"
    s = ss.get(k).unwrap_or(0)
    q = qs.get(k).unwrap_or(0)
    mean = fmt4(float(s) / float(n))
    var vr = "NA"
    if n >= 2:
        num = n * q - s * s
        vr = fmt4(float(num) / float(n * (n - 1)))
    return k + "\t" + str(n) + "\t" + mean + "\t" + vr

def main():
    """Read the stream, answer queries, print the summary."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var ns: dict[str, int] = {}
    var ss: dict[str, int] = {}
    var qs: dict[str, int] = {}
    var bad = 0
    for line in text.split("\n"):
        toks = [t for t in line.split(" ") if t != ""]
        if len(toks) == 0:
            continue
        if len(toks) != 2:
            eprint("malformed line")
            bad += 1
            continue
        a = toks[0]
        b = toks[1]
        if a == "?":
            if valid_key(b):
                print(stat_line(b, ns, ss, qs))
            else:
                eprint("malformed line")
                bad += 1
        elif valid_key(a) and valid_val(b):
            v = b.parse_int().unwrap()
            ns.set(a, ns.get(a).unwrap_or(0) + 1)
            ss.set(a, ss.get(a).unwrap_or(0) + v)
            qs.set(a, qs.get(a).unwrap_or(0) + v * v)
        else:
            eprint("malformed line")
            bad += 1
    print("== final")
    for k in sorted(ns.keys()):
        print(stat_line(k, ns, ss, qs))
    print("malformed " + str(bad))
```