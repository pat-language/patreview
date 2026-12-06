```pat
"""Filter FASTQ records by length and mean quality."""

def valid(h: str, s: str, p: str, q: str) -> bool:
    """Check that a record is well-formed.

    h: the header line.
    s: the sequence line.
    p: the separator line.
    q: the quality line.
    returns: true when well-formed.
    """
    if len(h) == 0 or h[0] != '@':
        return false
    if len(p) == 0 or p[0] != '+':
        return false
    if len(s) != len(q):
        return false
    for c in s:
        if not (c == 'A' or c == 'C' or c == 'G' or c == 'T' or c == 'N'):
            return false
    for c in q:
        code = int(c)
        if code < 33 or code > 126:
            return false
    return true

def main() throws IoError:
    """Read stdin, filter records, print the kept ones.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) == 0:
        return
    header = lines[0].trim().split(" ")
    minlen = header[0].parse_int().unwrap()
    minq = header[1].parse_int().unwrap()
    var i = 1
    var r = 1
    while i < len(lines):
        if i + 3 >= len(lines):
            eprint(f"error: malformed record {r}")
            exit(2)
        h = lines[i]
        s = lines[i + 1]
        p = lines[i + 2]
        q = lines[i + 3]
        if not valid(h, s, p, q):
            eprint(f"error: malformed record {r}")
            exit(2)
        var tot = 0
        for c in q:
            tot += int(c) - 33
        if len(s) >= minlen and tot >= minq * len(s):
            print(h)
            print(s)
            print("+")
            print(q)
        i += 4
        r += 1
```