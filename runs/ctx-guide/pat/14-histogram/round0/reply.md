```pat
"""Integer histogram with ASCII bars."""

def is_valid(s: str) -> bool:
    """Check that a line is an optional minus and 1 to 12 digits.

    s: the line.
    returns: true when valid.
    """
    var start = 0
    if len(s) > 0 and s[0] == '-':
        start = 1
    n = len(s) - start
    if n < 1 or n > 12:
        return false
    for i in range(start, len(s)):
        c = s[i]
        if c < '0' or c > '9':
            return false
    return true

def main() throws IoError:
    """Read stdin and print the histogram.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    b = lines[0].trim().parse_int().unwrap()
    var counts: dict[int, int] = {}
    var invalid = 0
    var first = true
    var kmin = 0
    var kmax = 0
    for i in range(1, len(lines)):
        s = lines[i]
        if not is_valid(s):
            eprint(f"invalid line {i}")
            invalid += 1
            continue
        x = s.parse_int().unwrap()
        var k = x / b
        if x % b != 0 and x < 0:
            k -= 1
        counts.set(k, counts.get(k).unwrap_or(0) + 1)
        if first:
            kmin = k
            kmax = k
            first = false
        else:
            if k < kmin:
                kmin = k
            if k > kmax:
                kmax = k
    if not first:
        maxc = max(counts.values())
        tab = "\t"
        for k in range(kmin, kmax + 1):
            c = counts.get(k).unwrap_or(0)
            n = c * 40 / maxc
            bar = "".join(["#" for _ in range(n)])
            lo = k * b
            hi = lo + b - 1
            print(f"{lo}{tab}{hi}{tab}{c}{tab}{bar}")
    print(f"invalid {invalid}")
```