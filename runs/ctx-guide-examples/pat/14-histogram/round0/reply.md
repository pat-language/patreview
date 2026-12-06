```pat
"""Integer histogram with ASCII bars."""

def is_valid(s: str) -> bool:
    """Check that a line is an optional minus then 1 to 12 digits.

    s: the line.
    returns: true when valid.
    """
    var start = 0
    if len(s) > 0 and s[0] == '-':
        start = 1
    digits = len(s) - start
    if digits < 1 or digits > 12:
        return false
    for i in range(start, len(s)):
        c = s[i]
        if c < '0' or c > '9':
            return false
    return true

def floor_bin(x: int, b: int) -> int:
    """Floor division of x by a positive b.

    x: the value.
    b: the bin width.
    returns: the bin index.
    """
    q = x / b
    if x % b != 0 and x < 0:
        return q - 1
    return q

def main() throws IoError:
    """Read the width and values, print the histogram.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    b = lines[0].trim().parse_int().expect("width")
    var ks: list[int] = []
    var invalid = 0
    for i in range(1, len(lines)):
        s = lines[i]
        if is_valid(s):
            x = s.parse_int().unwrap()
            ks.append(floor_bin(x, b))
        else:
            eprint(f"invalid line {i + 1}")
            invalid += 1
    if len(ks) > 0:
        lo = min(ks)
        hi = max(ks)
        var counts = [0 for _ in range(hi - lo + 1)]
        for k in ks:
            counts[k - lo] += 1
        maxcount = max(counts)
        for j in range(len(counts)):
            cnt = counts[j]
            n = cnt * 40 / maxcount
            bar = "".join(["#" for _ in range(n)])
            start = (lo + j) * b
            end = start + b - 1
            print(f"{start}\t{end}\t{cnt}\t{bar}")
    print(f"invalid {invalid}")
```