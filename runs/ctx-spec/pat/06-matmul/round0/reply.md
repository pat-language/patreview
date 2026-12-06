```pat
"""Integer matrix product."""

def tokens(line: str) -> list[str]:
    """Split a line on spaces, dropping empty pieces.

    line: the text.
    returns: the non-empty tokens.
    """
    var out: list[str] = []
    for t in line.split(" "):
        if len(t) > 0:
            out.append(t.clone())
    return out

def is_digits(s: str) -> bool:
    """Tell whether a token is one or more decimal digits.

    s: the token.
    returns: true when all characters are digits and there is at least one.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def is_entry(s: str) -> bool:
    """Tell whether a token is a valid entry.

    s: the token.
    returns: true for an optional minus then digits.
    """
    if s.starts_with("-"):
        return is_digits(s.slice(1, len(s)))
    return is_digits(s)

def is_dim(s: str) -> bool:
    """Tell whether a token is a valid dimension.

    s: the token.
    returns: true for digits with a value of at least 1.
    """
    if not is_digits(s):
        return false
    match s.parse_int():
        case Some(v):
            return v >= 1
        case None:
            return false

def parse_block(lines: list[str], start: int) -> list[list[int]]:
    """Parse a dimension line and the matrix rows after it.

    lines: all input lines.
    start: the index of the dimension line.
    returns: the rows, or an empty list when malformed.
    """
    var rows: list[list[int]] = []
    if start >= len(lines):
        return rows
    var h = tokens(lines[start])
    if len(h) != 2:
        return rows
    if not is_dim(h[0]) or not is_dim(h[1]):
        return rows
    r = h[0].parse_int().unwrap()
    c = h[1].parse_int().unwrap()
    if start + 1 + r > len(lines):
        return rows
    for i in range(r):
        var t = tokens(lines[start + 1 + i])
        if len(t) != c:
            return []
        var row: list[int] = []
        for x in t:
            if not is_entry(x):
                return []
            match x.parse_int():
                case Some(v):
                    row.append(v)
                case None:
                    return []
        rows.append(move row)
    return rows

def malformed():
    """Report malformed input and exit with code 2."""
    print("malformed input")
    exit(2)

def main():
    """Read two matrices and print their product."""
    var text = read_file("/dev/stdin").unwrap_or("")
    if not text.ends_with("\n"):
        malformed()
        return
    var lines = text.split("\n")
    lines.pop()
    a = parse_block(lines, 0)
    if len(a) == 0:
        malformed()
        return
    n1 = 1 + len(a)
    b = parse_block(lines, n1)
    if len(b) == 0:
        malformed()
        return
    if n1 + 1 + len(b) != len(lines):
        malformed()
        return
    c = len(a[0])
    p = len(b)
    if c != p:
        print("dimension mismatch")
        exit(1)
        return
    q = len(b[0])
    for i in range(len(a)):
        var parts: list[str] = []
        for j in range(q):
            var s = 0
            for k in range(c):
                s += a[i][k] * b[k][j]
            parts.append(f"{s}")
        print(" ".join(parts))
```