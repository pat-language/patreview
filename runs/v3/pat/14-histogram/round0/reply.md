```pat
"""Integer histogram with ASCII bars."""

def valid(s: str) -> bool:
    """Check that a line is an optional minus and 1 to 12 digits.

    s: the line.
    returns: true when valid.
    """
    var digits = 0
    var first = true
    for c in s:
        if first and c == '-':
            first = false
            continue
        first = false
        if c >= '0' and c <= '9':
            digits += 1
        else:
            return false
    return digits >= 1 and digits <= 12

def main():
    """Read integers, bin them, print the histogram."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    if len(lines) > 0 and lines[len(lines) - 1] == "":
        lines.pop()
    if len(lines) == 0:
        print("invalid 0")
        return
    var b = lines[0].parse_int().unwrap_or(1)
    var counts: dict[int, int] = {}
    var lo = 0
    var hi = 0
    var any_valid = false
    var invalid = 0
    for i in range(1, len(lines)):
        var s = lines[i]
        if not valid(s):
            eprint("invalid line")
            invalid += 1
            continue
        var x = s.parse_int().unwrap_or(0)
        var k = x / b
        if x % b != 0 and x < 0:
            k -= 1
        if not any_valid:
            lo = k
            hi = k
            any_valid = true
        if k < lo:
            lo = k
        if k > hi:
            hi = k
        counts.set(k, counts.get(k).unwrap_or(0) + 1)
    if any_valid:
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
            var l = k * b
            var h = l + b - 1
            print(f"{l}\t{h}\t{c}\t{bar}")
    print(f"invalid {invalid}")
```