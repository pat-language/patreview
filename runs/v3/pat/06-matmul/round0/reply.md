```pat
"""Integer matrix product."""

from std.fs import read_file

def fail():
    """Report malformed input and exit with code 2."""
    print("malformed input")
    exit(2)

def is_digits(s: str) -> bool:
    """Tell whether a string is one or more decimal digits.

    s: the text.
    returns: true when it has only digits and at least one.
    """
    if len(s) == 0:
        return false
    for ch in s:
        if ch < '0' or ch > '9':
            return false
    return true

def is_entry(s: str) -> bool:
    """Tell whether a token is a valid matrix entry.

    s: the token.
    returns: true for an optional minus followed by digits.
    """
    if s.starts_with("-"):
        return is_digits(s.slice(1, len(s)))
    return is_digits(s)

def tokens(line: str) -> list[str]:
    """Split a line on spaces, dropping empty pieces.

    line: the line.
    returns: the tokens.
    """
    var out: list[str] = []
    for t in line.split(" "):
        if len(t) > 0:
            out.append(t)
    return out

def read_matrix(lines: list[str], pos: var int) -> list[list[int]]:
    """Read one matrix from the lines, exiting on malformed input.

    lines: all the input lines.
    pos: the index of the next line to read; advanced.
    returns: the rows of the matrix.
    """
    var rows: list[list[int]] = []
    if pos >= len(lines):
        fail()
    var dims = tokens(lines[pos])
    if len(dims) != 2:
        fail()
    if not is_digits(dims[0]) or not is_digits(dims[1]):
        fail()
    var r = dims[0].parse_int().unwrap_or(0)
    var c = dims[1].parse_int().unwrap_or(0)
    if r < 1 or c < 1:
        fail()
    pos += 1
    for i in range(r):
        if pos >= len(lines):
            fail()
        var toks = tokens(lines[pos])
        if len(toks) != c:
            fail()
        var row: list[int] = []
        for t in toks:
            if not is_entry(t):
                fail()
            row.append(t.parse_int().unwrap_or(0))
        rows.append(move row)
        pos += 1
    return rows

def main():
    """Read two matrices from stdin and print their product."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    if len(lines) == 0:
        fail()
    if lines[len(lines) - 1] != "":
        fail()
    lines.pop()
    var pos = 0
    var a = read_matrix(lines, pos)
    var b = read_matrix(lines, pos)
    if pos != len(lines):
        fail()
    var r = len(a)
    var c = len(a[0])
    var p = len(b)
    var q = len(b[0])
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