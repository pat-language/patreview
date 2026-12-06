```pat
"""Filter FASTQ records on stdin by minimum length and mean quality."""

def seq_ok(s: str) -> bool:
    """Check that a sequence holds only A, C, G, T or N.

    s: the sequence line.
    returns: true when every char is allowed.
    """
    for c in s:
        if not (c == 'A' or c == 'C' or c == 'G' or c == 'T' or c == 'N'):
            return false
    return true

def qual_ok(q: str) -> bool:
    """Check that every quality char has an ASCII code from 33 to 126.

    q: the quality line.
    returns: true when all chars are in range.
    """
    for c in q:
        code = int(c)
        if code < 33 or code > 126:
            return false
    return true

def qual_sum(q: str) -> int:
    """Sum the base qualities of a quality line.

    q: the quality line.
    returns: the sum of code minus 33 over its chars.
    """
    var t = 0
    for c in q:
        t += int(c) - 33
    return t

def well_formed(h: str, s: str, p: str, q: str) -> bool:
    """Check the four lines of one record.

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
    if not seq_ok(s):
        return false
    if len(q) != len(s):
        return false
    return qual_ok(q)

def main() throws IoError:
    """Read the input, filter the records, stop at the first malformed one.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) == 0:
        return
    parts = [w for w in lines[0].trim().split(" ") if w != ""]
    minlen = parts[0].parse_int().unwrap_or(1)
    minq = parts[1].parse_int().unwrap_or(0)
    var r = 1
    while true:
        base = 1 + 4 * (r - 1)
        if base >= len(lines):
            break
        if base + 3 >= len(lines):
            eprint(f"error: malformed record {r}")
            exit(2)
        h = lines[base]
        s = lines[base + 1]
        p = lines[base + 2]
        q = lines[base + 3]
        if not well_formed(h, s, p, q):
            eprint(f"error: malformed record {r}")
            exit(2)
        n = len(s)
        if n >= minlen and qual_sum(q) >= minq * n:
            print(h)
            print(s)
            print("+")
            print(q)
        r += 1
```