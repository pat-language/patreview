```pat
"""Integer histogram with ASCII bars."""

def is_valid(s: str) -> bool:
    """Tell whether a line is an optional minus then 1 to 12 digits.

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
    """Read the width and the values, print the histogram."""
    var text = read_file("/dev/stdin").unwrap()
    var lines = text.split("\n")
    var n = len(lines)
    if n > 0 and lines[n - 1] == "":
        n -= 1
    var b = lines[0].parse_int().unwrap()
    var counts: dict[int, int] = {}
    var have = false
    var lo = 0
    var hi = 0
    var invalid = 0
    for i in range(1, n):
        var s = lines[i]
        if not is_valid(s):
            eprint(f"invalid line: {s}")
            invalid += 1
            continue
        var x = s.parse_int().unwrap()
        var k = x / b
        if x % b != 0 and x < 0:
            k -= 1
        counts.set(k, counts.get(k).unwrap_or(0) + 1)
        if not have:
            lo = k
            hi = k
            have = true
        else:
            if k < lo:
                lo = k
            if k > hi:
                hi = k
    if have:
        var maxc = 0
        for k in range(lo, hi + 1):
            var c = counts.get(k).unwrap_or(0)
            if c > maxc:
                maxc = c
        for k in range(lo, hi + 1):
            var c = counts.get(k).unwrap_or(0)
            var len_bar = c * 40 / maxc
            var bar = ""
            for j in range(len_bar):
                bar = bar + "#"
            var l = k * b
            var h = l + b - 1
            print(f"{l}\t{h}\t{c}\t{bar}")
    print(f"invalid {invalid}")
```