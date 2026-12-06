```pat
"""Integer matrix product with strict input validation."""

def all_digits(s: str, start: int) -> bool:
    """Check that s[start:] is a non-empty run of digits.

    s: the token.
    start: first index to check.
    returns: true if valid.
    """
    if len(s) <= start:
        return false
    var i = start
    while i < len(s):
        c = s[i]
        if c < '0' or c > '9':
            return false
        i += 1
    return true

def tokens(line: str) -> list[str]:
    """Split a line on spaces, dropping empty pieces.

    line: the line.
    returns: the tokens.
    """
    return [w for w in line.split(" ") if w != ""]

def parse_dims(line: str) -> list[int]:
    """Parse a dimension line.

    line: the line.
    returns: two values, or an empty list when malformed.
    """
    var out: list[int] = []
    ts = tokens(line)
    if len(ts) != 2:
        return out
    for t in ts:
        if not all_digits(t, 0) or len(t) > 9:
            return []
        match t.parse_int():
            case Some(v):
                if v < 1:
                    return []
                out.append(v)
            case None:
                return []
    return out

def parse_rows(lines: list[str], start: int, count: int, width: int) -> list[list[int]]:
    """Parse matrix rows.

    lines: all input lines.
    start: index of the first row.
    count: number of rows.
    width: entries per row.
    returns: the rows, or an empty list when malformed.
    """
    var rows: list[list[int]] = []
    for i in range(count):
        ts = tokens(lines[start + i])
        if len(ts) != width:
            return []
        var row: list[int] = []
        for t in ts:
            s = 1 if t[0] == '-' else 0
            if not all_digits(t, s) or len(t) > 18:
                return []
            match t.parse_int():
                case Some(v):
                    row.append(v)
                case None:
                    return []
        rows.append(move row)
    return rows

def malformed():
    """Report malformed input and exit with status 2."""
    print("malformed input")
    exit(2)

def main() throws IoError:
    """Read two matrices and print their product.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) < 1:
        malformed()
    d1 = parse_dims(lines[0])
    if len(d1) != 2:
        malformed()
    r = d1[0]
    c = d1[1]
    if len(lines) < r + 2:
        malformed()
    d2 = parse_dims(lines[r + 1])
    if len(d2) != 2:
        malformed()
    p = d2[0]
    q = d2[1]
    if len(lines) != r + 2 + p:
        malformed()
    a = parse_rows(lines, 1, r, c)
    if len(a) != r:
        malformed()
    b = parse_rows(lines, r + 2, p, q)
    if len(b) != p:
        malformed()
    if c != p:
        print("dimension mismatch")
        exit(1)
    for i in range(r):
        var vals: list[str] = []
        for j in range(q):
            var s = 0
            for k in range(c):
                s += a[i][k] * b[k][j]
            vals.append(str(s))
        print(" ".join(vals))
```