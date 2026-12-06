```pat
"""Streaming mean and variance per key."""

def is_key(t: str) -> bool:
    """Tell whether a token is a valid key.

    t: the token.
    returns: true for one or more characters of A-Z a-z 0-9 _.
    """
    if len(t) == 0:
        return false
    for c in t:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def is_int(t: str) -> bool:
    """Tell whether a token is an optional minus and 1 to 7 digits.

    t: the token.
    returns: true if it is such an integer.
    """
    var body = t
    if t.starts_with("-"):
        body = t.slice(1, len(t))
    if len(body) < 1 or len(body) > 7:
        return false
    for c in body:
        if c < '0' or c > '9':
            return false
    return true

def stat_line(key: str, n: int, s: int, q: int) -> str:
    """Format one statistics line.

    key: the key.
    n: the count of values.
    s: the sum of values.
    q: the sum of squares.
    returns: the line without newline.
    """
    if n == 0:
        return f"{key}\t0\tNA\tNA"
    var mean = float(s) / float(n)
    if n == 1:
        return f"{key}\t1\t{mean:.4f}\tNA"
    var v = float(n * q - s * s) / float(n * (n - 1))
    return f"{key}\t{n}\t{mean:.4f}\t{v:.4f}"

def main():
    """Read the stream, answer queries, print the summary."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var ns: dict[str, int] = {}
    var ss: dict[str, int] = {}
    var qs: dict[str, int] = {}
    var bad = 0
    for line in text.split("\n"):
        var toks: list[str] = []
        for t in line.split(" "):
            if len(t) > 0:
                toks.append(t)
        if len(toks) == 0:
            continue
        if len(toks) == 2 and toks[0] == "?":
            var k = toks[1]
            if is_key(k):
                print(stat_line(k, ns.get(k).unwrap_or(0), ss.get(k).unwrap_or(0), qs.get(k).unwrap_or(0)))
            else:
                eprint("malformed line")
                bad += 1
        elif len(toks) == 2 and is_key(toks[0]) and is_int(toks[1]):
            var k = toks[0]
            var x = toks[1].parse_int().unwrap_or(0)
            ns.set(k, ns.get(k).unwrap_or(0) + 1)
            ss.set(k, ss.get(k).unwrap_or(0) + x)
            qs.set(k, qs.get(k).unwrap_or(0) + x * x)
        else:
            eprint("malformed line")
            bad += 1
    print("== final")
    for k in sorted(ns.keys()):
        print(stat_line(k, ns.get(k).unwrap_or(0), ss.get(k).unwrap_or(0), qs.get(k).unwrap_or(0)))
    print(f"malformed {bad}")
```