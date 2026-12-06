```pat
"""Longest open reading frame in the forward frames."""

TABLE = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"

def base(c: char) -> int:
    """Index of a base in the order T C A G.

    c: the base.
    returns: its index.
    """
    var r = match c:
        case 'T': 0
        case 'C': 1
        case 'A': 2
        case _: 3
    return r

def codon(seq: str, i: int) -> int:
    """Codon index at a 0-based position.

    seq: the sequence.
    i: the position.
    returns: the index into the genetic code table.
    """
    return 16 * base(seq[i]) + 4 * base(seq[i + 1]) + base(seq[i + 2])

def process(id: str, seq: str) -> str:
    """Describe the longest ORF of a record.

    id: the record id.
    seq: the sequence.
    returns: the output line.
    """
    var n = len(seq)
    var best_len = 0
    var best_p = 0
    var best_f = 0
    var best_i = 0
    for f in range(3):
        var i = f
        var start = -1
        while i + 3 <= n:
            var code = codon(seq, i)
            if start < 0:
                if code == 35:
                    start = i
            else:
                if TABLE[code] == '*':
                    var length = i + 3 - start
                    if length > best_len or (length == best_len and start < best_p):
                        best_len = length
                        best_p = start
                        best_f = f
                        best_i = i
                    start = -1
            i += 3
    if best_len == 0:
        return id + "\tnone"
    var prot = ""
    var j = best_p
    while j < best_i:
        prot += str(TABLE[codon(seq, j)])
        j += 3
    var aa = (best_i - best_p) / 3
    return f"{id}\t{best_f + 1}\t{best_p + 1}\t{best_i + 3}\t{aa}\t{prot}"

def main():
    """Read FASTA from stdin and print each record's longest ORF."""
    var text = read_file("/dev/stdin").unwrap()
    var lines = text.split("\n")
    var have = false
    var id = ""
    var seq = ""
    for line in lines:
        if line.starts_with(">"):
            if have:
                print(process(id, seq))
            have = true
            seq = ""
            id = ""
            var rest = line.slice(1, len(line))
            for c in rest:
                if c == ' ' or c == '\t':
                    break
                id += str(c)
        elif len(line) > 0:
            seq += line
    if have:
        print(process(id, seq))
```