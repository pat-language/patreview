```pat
"""Streaming mean and variance per key."""

def is_key(t: str) -> bool:
    """Tell whether a token is a valid key.

    t: the token.
    returns: true when it is one or more of A-Z a-z 0-9 _.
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
    returns: true when it is such an integer.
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

def stat_line(key: str, st: list[int]) -> str:
    """Format a statistics line.

    key: the key.
    st: count, sum and sum of squares.
    returns: the tab-separated line.
    """
    n = st[0]
    if n == 0:
        return f"{key}\t0\tNA\tNA"
    s = st[1]
    mean = float(s) / float(n)
    if n < 2:
        return f"{key}\t{n}\t{mean:.4f}\tNA"
    v = float(n * st[2] - s * s) / float(n * (n - 1))
    return f"{key}\t{n}\t{mean:.4f}\t{v:.4f}"

def main():
    """Read the stream, answer queries, print the summary."""
    text = read_file("/dev/stdin").unwrap_or("")
    var d: dict[str, list[int]] = {}
    var out: list[str] = []
    var bad = 0
    for line in text.split("\n"):
        toks = [t for t in line.split(" ") if t != ""]
        if len(toks) == 0:
            continue
        if len(toks) == 2 and toks[0] == "?" and is_key(toks[1]):
            k = toks[1]
            out.append(stat_line(k, d.get(k).unwrap_or([0, 0, 0])))
        elif len(toks) == 2 and is_key(toks[0]) and is_int(toks[1]):
            k = toks[0]
            x = toks[1].parse_int().unwrap()
            old = d.get(k).unwrap_or([0, 0, 0])
            d.set(k, [old[0] + 1, old[1] + x, old[2] + x * x])
        else:
            eprint("malformed line")
            bad += 1
    out.append("== final")
    for k in sorted(d.keys()):
        out.append(stat_line(k, d.get(k).unwrap()))
    out.append(f"malformed {bad}")
    for l in out:
        print(l)
```