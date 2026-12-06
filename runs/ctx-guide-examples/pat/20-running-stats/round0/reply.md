```pat
"""Streaming mean and sample variance per key, with mid-stream queries."""

def is_key(s: str) -> bool:
    """Check that a token is a valid key.

    s: the token.
    returns: true when it is one or more of A-Z a-z 0-9 _.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def is_value(s: str) -> bool:
    """Check that a token is an optional minus and 1 to 7 digits.

    s: the token.
    returns: true when it is such an integer.
    """
    var body = s
    if len(s) > 0 and s[0] == '-':
        body = s[1:]
    if len(body) < 1 or len(body) > 7:
        return false
    for c in body:
        if c < '0' or c > '9':
            return false
    return true

def stat_line(key: str, counts: dict[str, int], sums: dict[str, int], sqs: dict[str, int]) -> str:
    """Render the statistics of one key.

    key: the key.
    counts: value counts by key.
    sums: sums by key.
    sqs: sums of squares by key.
    returns: the tab-separated statistics line.
    """
    n = counts.get(key).unwrap_or(0)
    if n == 0:
        return f"{key}\t0\tNA\tNA"
    s = sums[key]
    q = sqs[key]
    mean = float(s) / float(n)
    if n == 1:
        return f"{key}\t1\t{mean:.4f}\tNA"
    num = n * q - s * s
    v = float(num) / float(n * (n - 1))
    return f"{key}\t{n}\t{mean:.4f}\t{v:.4f}"

def main() throws IoError:
    """Read the stream and print queries, then the final summary.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var counts: dict[str, int] = {}
    var sums: dict[str, int] = {}
    var sqs: dict[str, int] = {}
    var bad = 0
    for line in lines:
        toks = [w for w in line.split(" ") if w != ""]
        if len(toks) == 0:
            continue
        if len(toks) != 2:
            eprint(f"malformed: {line}")
            bad += 1
            continue
        if toks[0] == "?":
            if is_key(toks[1]):
                print(stat_line(toks[1], counts, sums, sqs))
            else:
                eprint(f"malformed: {line}")
                bad += 1
            continue
        if is_key(toks[0]) and is_value(toks[1]):
            k = toks[0]
            x = toks[1].parse_int().unwrap()
            counts.set(k, counts.get(k).unwrap_or(0) + 1)
            sums.set(k, sums.get(k).unwrap_or(0) + x)
            sqs.set(k, sqs.get(k).unwrap_or(0) + x * x)
        else:
            eprint(f"malformed: {line}")
            bad += 1
    print("== final")
    for k in sorted(counts.keys()):
        print(stat_line(k, counts, sums, sqs))
    print(f"malformed {bad}")
```