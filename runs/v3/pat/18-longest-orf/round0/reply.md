```pat
"""Longest open reading frame in the forward frames of each FASTA record."""

TABLE = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"

def idx(c: char) -> int:
    """Index of a base in the order T C A G.

    c: the base.
    returns: its index.
    """
    var code = match c:
        case 'T': 0
        case 'C': 1
        case 'A': 2
        case _: 3
    return code

def report(rid: str, seq: str):
    """Print the longest ORF line of a record.

    rid: the record id.
    seq: the sequence.
    """
    var n = len(seq)
    var bestlen = 0
    var bests = -1
    var bestf = 0
    for f in range(3):
        var start = -1
        var i = f
        while i + 3 <= n:
            var codon = seq[i:i + 3]
            if start < 0:
                if codon == "ATG":
                    start = i
            elif codon == "TAA" or codon == "TAG" or codon == "TGA":
                var length = i + 3 - start
                if length > bestlen or (length == bestlen and start < bests):
                    bestlen = length
                    bests = start
                    bestf = f + 1
                start = -1
            i += 3
    if bests < 0:
        print(f"{rid}\tnone")
        return
    var prot = ""
    var j = bests
    var endp = bests + bestlen - 3
    while j < endp:
        var k = 16 * idx(seq[j]) + 4 * idx(seq[j + 1]) + idx(seq[j + 2])
        prot = prot + str(TABLE[k])
        j += 3
    print(f"{rid}\t{bestf}\t{bests + 1}\t{bests + bestlen}\t{len(prot)}\t{prot}")

def main():
    """Read FASTA from stdin and print the longest ORF per record."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var have = false
    var rid = ""
    var seq = ""
    for line in text.split("\n"):
        if len(line) == 0:
            continue
        if line[0] == '>':
            if have:
                report(rid, seq)
            have = true
            seq = ""
            var name = ""
            var rest = line.slice(1, len(line))
            for c in rest:
                if c == ' ' or c == '\t':
                    break
                name = name + str(c)
            rid = name
        else:
            seq = seq + line
    if have:
        report(rid, seq)
```