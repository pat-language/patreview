```pat
"""Integer matrix product."""

from std.io import exit

def bad():
    """Report malformed input and exit with code 2."""
    print("malformed input")
    exit(2)

def parse_row(line: str, n: int, entries: bool) -> Option[list[int]]:
    """Parse one line of n integer tokens.

    line: the line.
    n: the expected token count.
    entries: true if tokens may be negative.
    returns: the numbers, or None if the line is malformed.
    """
    var out: list[int] = []
    for t in line.split(" "):
        if t == "":
            continue
        var body = t
        if entries and t.starts_with("-"):
            body = t.slice(1, len(t))
        if len(body) == 0:
            return None
        for ch in body:
            if ch < '0' or ch > '9':
                return None
        match t.parse_int():
            case Some(v):
                out.append(v)
            case None:
                return None
    if len(out) != n:
        return None
    return Some(out)

def dims(lines: list[str], i: int) -> Option[list[int]]:
    """Parse a dimensions line.

    lines: all lines.
    i: the line index.
    returns: the two dimensions, or None.
    """
    if i >= len(lines):
        return None
    match parse_row(lines[i], 2, false):
        case Some(v):
            if v[0] < 1 or v[1] < 1:
                return None
            return Some(v)
        case None:
            return None

def read_mat(lines: list[str], start: int, r: int, c: int) -> Option[list[list[int]]]:
    """Parse r rows of c entries.

    lines: all lines.
    start: the first row's index.
    r: the row count.
    c: the column count.
    returns: the rows, or None.
    """
    if start + r > len(lines):
        return None
    var rows: list[list[int]] = []
    for i in range(r):
        match parse_row(lines[start + i], c, true):
            case Some(v):
                rows.append(v)
            case None:
                return None
    return Some(rows)

def main():
    """Read two matrices and print their product."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    if len(lines) > 0 and lines[len(lines) - 1] == "":
        lines.pop()
    var r = 0
    var c = 0
    var p = 0
    var q = 0
    var a: list[list[int]] = []
    var b: list[list[int]] = []
    match dims(lines, 0):
        case Some(v):
            r = v[0]
            c = v[1]
        case None:
            bad()
    match read_mat(lines, 1, r, c):
        case Some(m):
            a = m
        case None:
            bad()
    var idx = 1 + r
    match dims(lines, idx):
        case Some(v):
            p = v[0]
            q = v[1]
        case None:
            bad()
    match read_mat(lines, idx + 1, p, q):
        case Some(m):
            b = m
        case None:
            bad()
    if idx + 1 + p != len(lines):
        bad()
    if c != p:
        print("dimension mismatch")
        exit(1)
    for i in range(r):
        var parts: list[str] = []
        for j in range(q):
            var s = 0
            for k in range(c):
                s += a[i][k] * b[k][j]
            parts.append(f"{s}")
        print(" ".join(parts))
```