The error comes from `counts.set(k, counts.get(k)...)`: `set` borrows `counts` mutably while the argument still reads it. The fix reads the current count into a variable first and then calls `set`.

```pat
"""Integer histogram with ASCII bars."""

def valid(s: str) -> bool:
    """Check that a line is an optional minus and 1 to 12 digits.

    s: the line.
    returns: true when valid.
    """
    var start = 0
    if len(s) > 0 and s[0] == '-':
        start = 1
    var nd = len(s) - start
    if nd < 1 or nd > 12:
        return false
    for i in range(start, len(s)):
        var c = s[i]
        if c < '0' or c > '9':
            return false
    return true

def main():
    """Read integers, bin them, print the histogram."""
    var lines = read_file("/dev/stdin").unwrap().split("\n")
    var b = lines[0].parse_int().unwrap()
    var counts: dict[int, int] = {}
    var invalid = 0
    var has = false
    var lo = 0
    var hi = 0
    for i in range(1, len(lines) - 1):
        var s = lines[i]
        if not valid(s):
            invalid += 1
            eprint(f"invalid line: {s}")
            continue
        var x = s.parse_int().unwrap()
        var k = x / b
        if x % b != 0 and x < 0:
            k -= 1
        var cur = counts.get(k).unwrap_or(0)
        counts.set(k, cur + 1)
        if not has:
            has = true
            lo = k
            hi = k
        else:
            if k < lo:
                lo = k
            if k > hi:
                hi = k
    if has:
        var maxc = 0
        for k in range(lo, hi + 1):
            var c = counts.get(k).unwrap_or(0)
            if c > maxc:
                maxc = c
        for k in range(lo, hi + 1):
            var c = counts.get(k).unwrap_or(0)
            var n = c * 40 / maxc
            var bar = ""
            for j in range(n):
                bar = bar + "#"
            print(f"{k * b}\t{k * b + b - 1}\t{c}\t{bar}")
    print(f"invalid {invalid}")
```