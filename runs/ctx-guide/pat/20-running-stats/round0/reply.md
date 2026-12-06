```pat
"""Streaming mean and sample variance per key."""

def is_key(s: str) -> bool:
    """Check that a token is a valid key.

    s: the token.
    returns: true if it is one or more of A-Z a-z 0-9 _.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def is_int(s: str) -> bool:
    """Check that a token is an optional minus and 1 to 7 digits.

    s: the token.
    returns: true if valid.
    """
    var start = 0
    if len(s) > 0 and s[0] == '-':
        start = 1
    digits = len(s) - start
    if digits < 1 or digits > 7:
        return false
    for i in range(start, len(s)):
        c = s[i]
        if not (c >= '0' and c <= '9'):
            return false
    return true

def stat_line(key: str, st: list[int]) -> str:
    """Format a statistics line.

    key: the key.
    st: count, sum, sum of squares.
    returns: the line without newline.
    """
    n = st[0]
    if n == 0:
        return key + "\t0\tNA\tNA"
    mean = float(st[1]) / float(n)
    ms = f"{mean:.4f}"
    if n == 1:
        return key + "\t1\t" + ms + "\tNA"
    num = n * st[2] - st[1] * st[1]
    v = float(num) / float(n * (n - 1))
    vs = f"{v:.4f}"
    return key + "\t" + str(n) + "\t" + ms + "\t" + vs

def main() throws IoError:
    """Read stdin, process the stream, print the summary.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var d: dict[str, list[int]] = {}
    var bad = 0
    for line in lines:
        toks = [w for w in line.split(" ") if w != ""]
        if len(toks) == 0:
            continue
        if len(toks) != 2:
            eprint(f"malformed: {line}")
            bad += 1
            continue
        if toks[0] == "?" and is_key(toks[1]):
            k = toks[1]
            if k in d:
                print(stat_line(k, d[k]))
            else:
                print(k + "\t0\tNA\tNA")
        elif is_key(toks[0]) and is_int(toks[1]):
            k = toks[0]
            x = toks[1].parse_int().unwrap()
            if not (k in d):
                d.set(k, [0, 0, 0])
            d[k][0] += 1
            d[k][1] += x
            d[k][2] += x * x
        else:
            eprint(f"malformed: {line}")
            bad += 1
    print("== final")
    for k in sorted(d.keys()):
        print(stat_line(k, d[k]))
    print(f"malformed {bad}")
```