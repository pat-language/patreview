```pat
"""Filter FASTQ records by length and mean quality."""

def score(h: str, s: str, p: str, q: str) -> int:
    """Check a record and sum its base qualities.

    h: the header line.
    s: the sequence line.
    p: the separator line.
    q: the quality line.
    returns: the quality sum, or -1 when the record is malformed.
    """
    if not h.starts_with("@"):
        return -1
    if not p.starts_with("+"):
        return -1
    var n = s.byte_len()
    if q.byte_len() != n:
        return -1
    var total = 0
    for i in range(n):
        var c = int(s.byte(i))
        if not (c == 65 or c == 67 or c == 71 or c == 84 or c == 78):
            return -1
        var k = int(q.byte(i))
        if k < 33 or k > 126:
            return -1
        total += k - 33
    return total

def main():
    """Read FASTQ from stdin and write the kept records."""
    var text = read_file("/dev/stdin").unwrap()
    var lines = text.split("\n")
    var n = len(lines)
    if n > 0 and lines[n - 1] == "":
        n -= 1
    if n == 0:
        return
    var parts = lines[0].split(" ")
    var minlen = parts[0].parse_int().unwrap()
    var minq = parts[1].parse_int().unwrap()
    var i = 1
    var r = 1
    while i < n:
        var bad = false
        if i + 3 >= n:
            bad = true
        else:
            var sc = score(lines[i], lines[i + 1], lines[i + 2], lines[i + 3])
            if sc < 0:
                bad = true
            else:
                var l = lines[i + 1].byte_len()
                if l >= minlen and sc >= minq * l:
                    print(lines[i])
                    print(lines[i + 1])
                    print("+")
                    print(lines[i + 3])
        if bad:
            eprint(f"error: malformed record {r}")
            exit(2)
        i += 4
        r += 1
```