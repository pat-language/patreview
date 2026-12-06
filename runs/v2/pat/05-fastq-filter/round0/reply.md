```pat
"""FASTQ filtering by length and mean quality."""

from std.fs import read_file
from std.io import exit, eprint


def valid(h: str, s: str, p: str, q: str) -> bool:
    """Tell whether a record is well-formed.

    h: the header line.
    s: the sequence line.
    p: the separator line.
    q: the quality line.
    returns: true when the record is well-formed.
    """
    if not h.starts_with("@"):
        return false
    if not p.starts_with("+"):
        return false
    var ls = s.byte_len()
    if q.byte_len() != ls:
        return false
    for j in range(ls):
        c = int(s.byte(j))
        if not (c == 65 or c == 67 or c == 71 or c == 84 or c == 78):
            return false
        k = int(q.byte(j))
        if k < 33 or k > 126:
            return false
    return true


def qsum(q: str) -> int:
    """Sum the base qualities of a quality line.

    q: the quality line.
    returns: the sum of (code - 33).
    """
    var t = 0
    for j in range(q.byte_len()):
        t += int(q.byte(j)) - 33
    return t


def main():
    """Filter the FASTQ records read from stdin."""
    text = read_file("/dev/stdin").unwrap()
    lines = text.split("\n")
    var n = len(lines)
    if n > 0 and lines[n - 1] == "":
        n -= 1
    if n == 0:
        return
    head = lines[0].trim().split(" ")
    minlen = head[0].parse_int().unwrap()
    minq = head[1].parse_int().unwrap()
    var i = 1
    var r = 1
    while i < n:
        if i + 3 >= n:
            eprint(f"error: malformed record {r}")
            exit(2)
        h = lines[i]
        s = lines[i + 1]
        p = lines[i + 2]
        q = lines[i + 3]
        if not valid(h, s, p, q):
            eprint(f"error: malformed record {r}")
            exit(2)
        l = s.byte_len()
        if l >= minlen and qsum(q) >= minq * l:
            print(h)
            print(s)
            print("+")
            print(q)
        i += 4
        r += 1
```