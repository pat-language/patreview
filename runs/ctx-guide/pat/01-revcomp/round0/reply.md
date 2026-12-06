```pat
"""Reverse complement of FASTA records read from stdin."""

def comp(c: char) -> char:
    """Complement one base, preserving case.

    c: the base.
    returns: its complement.
    """
    match c:
        case 'A':
            return 'T'
        case 'T':
            return 'A'
        case 'C':
            return 'G'
        case 'G':
            return 'C'
        case 'a':
            return 't'
        case 't':
            return 'a'
        case 'c':
            return 'g'
        case 'g':
            return 'c'
        case _:
            return c
    return c

def emit(header: str, seq: str):
    """Print a header and the wrapped reverse complement.

    header: the header line.
    seq: the forward sequence.
    """
    print(header)
    var line = ""
    for i in range(len(seq) - 1, -1, -1):
        line += comp(seq[i])
        if len(line) == 60:
            print(line)
            line = ""
    if len(line) > 0:
        print(line)

def main() throws IoError:
    """Read stdin and print reverse complements.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var header = ""
    var have = false
    var seq = ""
    for line in lines:
        if line == "":
            continue
        if line.starts_with(">"):
            if have:
                emit(header, seq)
            header = line
            have = true
            seq = ""
        else:
            seq += line
    if have:
        emit(header, seq)
```