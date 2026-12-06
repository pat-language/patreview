```pat
"""Reverse complement of FASTA records."""

from std.gzip import gz_open

def comp(c: char) -> char:
    """Complement of one base, preserving case.

    c: the base.
    returns: its complement.
    """
    var r = match c:
        case 'A': 'T'
        case 'C': 'G'
        case 'G': 'C'
        case 'T': 'A'
        case 'a': 't'
        case 'c': 'g'
        case 'g': 'c'
        case 't': 'a'
        case _: c
    return r

def flush(header: str, seq: list[char]):
    """Print a record with its reverse complement wrapped at 60.

    header: the header line.
    seq: the complemented bases, in input order.
    """
    print(header)
    var line: list[str] = []
    var i = len(seq) - 1
    while i >= 0:
        line.append(str(seq[i]))
        if len(line) == 60:
            print("".join(line))
            line.clear()
        i -= 1
    if len(line) > 0:
        print("".join(line))

def main():
    """Read FASTA from stdin, write reverse complements."""
    var g = gz_open("/dev/stdin", "r").unwrap()
    var header = ""
    var have = false
    var seq: list[char] = []
    for line in g:
        if len(line) == 0:
            continue
        if line.starts_with(">"):
            if have:
                flush(header, seq)
                seq.clear()
            header = line
            have = true
        else:
            for c in line:
                seq.append(comp(c))
    if have:
        flush(header, seq)
```