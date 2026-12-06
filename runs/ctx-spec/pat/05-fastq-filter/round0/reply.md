```pat
"""Filter FASTQ records by length and mean quality."""

from std.fs import read_file


def valid(h: str, s: str, p: str, q: str) -> bool:
    """Check that a record is well-formed.

    h: the header line.
    s: the sequence line.
    p: the plus line.
    q: the quality line.
    returns: true when well-formed.
    """
    if not h.starts_with("@"):
        return false
    if not p.starts_with("+"):
        return false
    if s.byte_len() != q.byte_len():
        return false
    for i in range(s.byte_len()):
        c = int(s.byte(i))
        if not (c == 65 or c == 67 or c == 71 or c == 84 or c == 78):
            return false
    for i in range(q.byte_len()):
        c = int(q.byte(i))
        if c < 33 or c > 126:
            return false
    return true


def qsum(q: str) -> int:
    """Sum the base qualities.

    q: the quality line.
    returns: the sum of (code - 33).
    """
    var t = 0
    for i in range(q.byte_len()):
        t += int(q.byte(i)) - 33
    return t


def main():
    """Read FASTQ from stdin and print the kept records."""
    text = read_file("/dev/stdin").unwrap()
    lines = text.split("\n")
    var n = len(lines)
    if n > 0 and lines[n - 1] == "":
        n -= 1
    if n == 0:
        return
    parts = lines[0].split(" ")
    minlen = parts[0].parse_int().unwrap()
    minq = parts[1].parse_int().unwrap()
    var r = 1
    var start = 1
    while start < n:
        if start + 4 > n:
            eprint(f"error: malformed record {r}")
            exit(2)
        h = lines[start]
        s = lines[start + 1]
        p = lines[start + 2]
        q = lines[start + 3]
        if not valid(h, s, p, q):
            eprint(f"error: malformed record {r}")
            exit(2)
        l = s.byte_len()
        if l >= minlen and qsum(q) >= minq * l:
            print(h)
            print(s)
            print("+")
            print(q)
        r += 1
        start += 4
```