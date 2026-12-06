The error was on line 65: `//` isn't an operator in pat. Integer `/` already truncates, so I replaced it with `/`.

```pat
"""Longest open reading frame in the forward frames."""

AA = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"

def base_index(c: char) -> int:
    """Index of a base in the order T C A G.

    c: the base.
    returns: its index.
    """
    if c == 'T':
        return 0
    if c == 'C':
        return 1
    if c == 'A':
        return 2
    return 3

def amino(seq: str, i: int) -> char:
    """Translate the codon at offset i.

    seq: the sequence.
    i: the 0-based codon start.
    returns: the amino acid, or * for a stop.
    """
    var k = 16 * base_index(seq[i]) + 4 * base_index(seq[i + 1]) + base_index(seq[i + 2])
    return AA[k]

def report(id: str, seq: str):
    """Print the longest ORF line of one record.

    id: the record id.
    seq: its sequence.
    """
    var n = len(seq)
    var best = 0
    var bestp = -1
    var bestf = 0
    for f0 in range(3):
        var p = -1
        var i = f0
        while i + 3 <= n:
            var a = amino(seq, i)
            if p < 0:
                if a == 'M' and seq[i + 1] == 'T' and seq[i + 2] == 'G':
                    p = i
            elif a == '*':
                var length = i + 3 - p
                if length > best or (length == best and p < bestp):
                    best = length
                    bestp = p
                    bestf = f0 + 1
                p = -1
            i += 3
    if bestp < 0:
        print(f"{id}\tnone")
        return
    var prot = ""
    var j = bestp
    while j < bestp + best - 3:
        prot = prot + str(amino(seq, j))
        j += 3
    var start = bestp + 1
    var end = bestp + best
    var aal = best / 3 - 1
    print(f"{id}\t{bestf}\t{start}\t{end}\t{aal}\t{prot}")

def main():
    """Read FASTA from stdin and print each record's longest ORF."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    var ids: list[str] = []
    var seqs: list[str] = []
    var have = false
    var cur = ""
    var cid = ""
    for line in lines:
        if len(line) == 0:
            continue
        if line.starts_with(">"):
            if have:
                ids.append(cid)
                seqs.append(cur)
            have = true
            cur = ""
            var k = 1
            var m = len(line)
            while k < m and line[k] != ' ' and line[k] != '\t':
                k += 1
            cid = line.slice(1, k)
        else:
            cur = cur + line
    if have:
        ids.append(cid)
        seqs.append(cur)
    for i in range(len(ids)):
        report(ids[i], seqs[i])
```