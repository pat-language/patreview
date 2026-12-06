```pat
"""CSV group-by with mean and median."""

def parse_value(v: str) -> Option[int]:
    """Parse an optional minus and 1 to 9 digits.

    v: the text.
    returns: the number, or None when malformed.
    """
    var n = len(v)
    var start = 0
    if n > 0 and v[0] == '-':
        start = 1
    var digits = n - start
    if digits < 1 or digits > 9:
        return None
    var val = 0
    for i in range(start, n):
        var d = "0123456789".find(str(v[i]))
        if d < 0:
            return None
        val = val * 10 + d
    if start == 1:
        val = -val
    return Some(val)

def valid_key(k: str) -> bool:
    """Check a key is non-empty and made of A-Z a-z 0-9 _.

    k: the key.
    returns: true when valid.
    """
    if len(k) == 0:
        return false
    for c in k:
        var ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def fmt2(h: int) -> str:
    """Format hundredths as a decimal with two digits.

    h: the value times 100.
    returns: the text.
    """
    var a = h
    var sign = ""
    if h < 0:
        a = -h
        sign = "-"
    var whole = a / 100
    var frac = a % 100
    var fs = str(frac)
    if frac < 10:
        fs = "0" + fs
    return sign + str(whole) + "." + fs

def mean_h(s: int, n: int) -> int:
    """Mean in hundredths, rounded half away from zero.

    s: the sum.
    n: the count.
    returns: the rounded mean times 100.
    """
    var a = s
    if s < 0:
        a = -s
    var q = (a * 200 + n) / (2 * n)
    if s < 0:
        return -q
    return q

def main():
    """Read stdin, group, print statistics."""
    var text = ""
    match read_file("/dev/stdin"):
        case Ok(t):
            text = t
        case Err(e):
            text = ""
    var idx: dict[str, int] = {}
    var groups: list[list[int]] = []
    var skipped = 0
    var lines = text.split("\n")
    for li in range(1, len(lines)):
        var line = lines[li]
        if len(line) == 0:
            continue
        var parts = line.split(",")
        var ok = false
        if len(parts) == 2 and valid_key(parts[0]):
            match parse_value(parts[1]):
                case Some(v):
                    ok = true
                    var k = parts[0]
                    if not idx.contains(k):
                        idx.set(k, len(groups))
                        var fresh: list[int] = []
                        groups.append(fresh)
                    var gi = idx[k]
                    groups[gi].append(v)
                case None:
                    ok = false
        if not ok:
            skipped += 1
            eprint("malformed line: " + line)
    var keys = sorted(idx.keys())
    for k in keys:
        var vs = groups[idx[k]].clone()
        vs.sort()
        var n = len(vs)
        var s = 0
        for x in vs:
            s += x
        var med = 0
        if n % 2 == 1:
            med = vs[n / 2] * 100
        else:
            med = (vs[n / 2 - 1] + vs[n / 2]) * 50
        print(f"{k}\t{n}\t{fmt2(mean_h(s, n))}\t{fmt2(med)}")
    print(f"skipped {skipped}")
```