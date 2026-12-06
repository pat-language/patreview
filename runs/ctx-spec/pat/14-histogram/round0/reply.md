```pat
"""Integer histogram with ASCII bars."""

def valid(s: str) -> bool:
    """Tell whether a line is an optional minus and 1 to 12 digits.

    s: the line.
    returns: true when valid.
    """
    var start = 0
    if len(s) > 0 and s[0] == '-':
        start = 1
    var digits = len(s) - start
    if digits < 1 or digits > 12:
        return false
    for i in range(start, len(s)):
        var c = s[i]
        if c < '0' or c > '9':
            return false
    return true

def main():
    """Read the bin width and values, then print the histogram."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    var n = len(lines)
    if n > 0 and lines[n - 1] == "":
        n -= 1
    var b = 1
    if n > 0:
        b = lines[0].trim().parse_int().unwrap_or(1)
    var d: dict[int, int] = {}
    var lo = 0
    var hi = 0
    var have = false
    var bad = 0
    for i in range(1, n):
        var s = lines[i]
        if not valid(s):
            bad += 1
            eprint("invalid line")
            continue
        var x = s.parse_int().unwrap()
        var q = x / b
        if x % b != 0 and x < 0:
            q -= 1
        d.set(q, d.get(q).unwrap_or(0) + 1)
        if not have:
            lo = q
            hi = q
            have = true
        else:
            if q < lo:
                lo = q
            if q > hi:
                hi = q
    if have:
        var maxc = 0
        for k in range(lo, hi + 1):
            var c = d.get(k).unwrap_or(0)
            if c > maxc:
                maxc = c
        for k in range(lo, hi + 1):
            var c = d.get(k).unwrap_or(0)
            var m = c * 40 / maxc
            var bar = ""
            for j in range(m):
                bar = bar + "#"
            var a = k * b
            var e = a + b - 1
            print(f"{a}\t{e}\t{c}\t{bar}")
    print(f"invalid {bad}")
```