```pat
"""Reverse complement of FASTA records."""

def comp(c: char) -> str:
    """Complement of one base, preserving case.

    c: the base.
    returns: its complement as a one-character string.
    """
    match c:
        case 'A': return "T"
        case 'C': return "G"
        case 'G': return "C"
        case 'T': return "A"
        case 'a': return "t"
        case 'c': return "g"
        case 'g': return "c"
        case 't': return "a"
        case 'n': return "n"
        case _: return "N"

def flush(seq: str):
    """Print the reverse complement of a sequence, wrapped at 60 columns.

    seq: the sequence.
    """
    var out: list[str] = []
    var i = len(seq) - 1
    while i >= 0:
        out.append(comp(seq[i]))
        i -= 1
    var j = 0
    while j < len(out):
        var e = min(j + 60, len(out))
        print("".join(out[j:e]))
        j += 60

def main():
    """Read FASTA from stdin and print each record's reverse complement."""
    var text = read_file("/dev/stdin").unwrap()
    var parts: list[str] = []
    for line in text.split("\n"):
        if len(line) == 0:
            continue
        if line.starts_with(">"):
            flush("".join(parts))
            parts.clear()
            print(line)
        else:
            parts.append(line)
    flush("".join(parts))
```