```pat
"""Reverse complement of FASTA records."""

def comp(c: char) -> str:
    """Complement of one base, case preserved.

    c: the base.
    returns: its complement as a one-character string.
    """
    var r = match c:
        case 'A': "T"
        case 'C': "G"
        case 'G': "C"
        case 'T': "A"
        case 'a': "t"
        case 'c': "g"
        case 'g': "c"
        case 't': "a"
        case 'n': "n"
        case _: "N"
    return r

def rc_line(line: str) -> str:
    """Reverse complement of one line.

    line: the sequence line.
    returns: its reverse complement.
    """
    var out: list[str] = []
    for i in range(len(line) - 1, -1, -1):
        out.append(comp(line[i]))
    return "".join(out)

def flush(parts: var list[str]):
    """Write the record's reverse complement, wrapped at 60, and reset.

    parts: reverse complements of the record's lines, in input order.
    """
    var ordered: list[str] = []
    for i in range(len(parts) - 1, -1, -1):
        ordered.append(parts[i].clone())
    var s = "".join(ordered)
    var n = len(s)
    var i = 0
    while i < n:
        print(s[i:min(i + 60, n)])
        i += 60
    parts.clear()

def main():
    """Read FASTA on stdin, write reverse complements."""
    var text = read_file("/dev/stdin").unwrap()
    var parts: list[str] = []
    for line in text.split("\n"):
        if len(line) == 0:
            continue
        if line.starts_with(">"):
            flush(parts)
            print(line)
        else:
            parts.append(rc_line(line))
    flush(parts)
```