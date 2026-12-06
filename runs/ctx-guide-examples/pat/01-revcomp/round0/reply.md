```pat
"""Reverse complement of FASTA records read from stdin."""

def comp(c: char) -> char:
    """Complement one nucleotide, keeping case.

    c: the nucleotide.
    returns: its complement.
    """
    return match c:
        case 'A': 'T'
        case 'T': 'A'
        case 'C': 'G'
        case 'G': 'C'
        case 'a': 't'
        case 't': 'a'
        case 'c': 'g'
        case 'g': 'c'
        case _: c

def flush(header: str, seq: list[char]):
    """Print a record with its reverse-complemented sequence wrapped at 60.

    header: the header line.
    seq: the sequence characters.
    """
    print(header)
    var out = ""
    var n = 0
    for i in range(len(seq) - 1, -1, -1):
        out += str(comp(seq[i]))
        n += 1
        if n == 60:
            print(out)
            out = ""
            n = 0
    if n > 0:
        print(out)

def main() throws IoError:
    """Read FASTA on stdin and print reverse complements.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var header = ""
    var have = false
    var seq: list[char] = []
    for line in lines:
        if line == "":
            continue
        if line[0] == '>':
            if have:
                flush(header, seq)
            header = line
            have = true
            seq.clear()
        else:
            for c in line:
                seq.append(c)
    if have:
        flush(header, seq)
```