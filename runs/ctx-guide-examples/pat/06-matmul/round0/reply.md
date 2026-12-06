```pat
"""Multiply two integer matrices read from stdin, with strict input validation."""

def is_digits(s: str) -> bool:
    """Whether a string is non-empty and all ASCII digits.

    s: the text.
    returns: true when it is only digits.
    """
    if len(s) == 0 or len(s) > 9:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def is_entry(s: str) -> bool:
    """Whether a token is a valid entry.

    s: the token.
    returns: true for an optional minus followed by digits.
    """
    if len(s) > 0 and s[0] == '-':
        return is_digits(s[1:])
    return is_digits(s)

def read_matrix(lines: list[str], pos: int) -> list[list[int]]:
    """Read a header line and its rows.

    lines: all input lines.
    pos: the index of the header line.
    returns: the rows, or an empty list when malformed.
    """
    var out: list[list[int]] = []
    if pos >= len(lines):
        return out
    h = [w for w in lines[pos].split(" ") if w != ""]
    if len(h) != 2 or not is_digits(h[0]) or not is_digits(h[1]):
        return out
    r = h[0].parse_int().unwrap()
    c = h[1].parse_int().unwrap()
    if r < 1 or c < 1:
        return out
    if pos + r >= len(lines):
        return out
    for i in range(r):
        toks = [w for w in lines[pos + 1 + i].split(" ") if w != ""]
        if len(toks) != c:
            return []
        var row: list[int] = []
        for t in toks:
            if not is_entry(t):
                return []
            row.append(t.parse_int().unwrap())
        out.append(move row)
    return out

def malformed():
    """Report malformed input and exit with status 2."""
    print("malformed input")
    exit(2)

def main() throws IoError:
    """Read both matrices and print their product.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    a = read_matrix(lines, 0)
    if len(a) == 0:
        malformed()
    pos2 = 1 + len(a)
    b = read_matrix(lines, pos2)
    if len(b) == 0:
        malformed()
    if len(lines) != pos2 + 1 + len(b):
        malformed()
    r = len(a)
    c = len(a[0])
    p = len(b)
    q = len(b[0])
    if c != p:
        print("dimension mismatch")
        exit(1)
    for i in range(r):
        var parts: list[str] = []
        for j in range(q):
            var s = 0
            for k in range(c):
                s += a[i][k] * b[k][j]
            parts.append(str(s))
        print(" ".join(parts))
```