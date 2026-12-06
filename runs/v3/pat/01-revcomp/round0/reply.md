```pat
"""Reverse complement of FASTA records read from stdin."""

def comp(c: char) -> str:
    """Complement of one base, preserving case.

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

def emit(header: str, parts: list[str]):
    """Print a record's header and its wrapped reverse complement.

    header: the header line.
    parts: the sequence lines of the record.
    """
    print(header)
    var seq = "".join(parts)
    var buf: list[str] = []
    for c in seq.reversed():
        buf.append(comp(c))
        if len(buf) == 60:
            print("".join(buf))
            buf.clear()
    if len(buf) > 0:
        print("".join(buf))

def main():
    """Read FASTA from stdin, write reverse complements."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var header = ""
    var have = false
    var parts: list[str] = []
    for line in text.split("\n"):
        if line.starts_with(">"):
            if have:
                emit(header, parts)
            header = line
            have = true
            parts = []
        elif len(line) > 0:
            parts.append(line)
    if have:
        emit(header, parts)
```