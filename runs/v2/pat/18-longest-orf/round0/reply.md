```pat
"""Longest open reading frame in the forward frames of each FASTA record."""

TABLE = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"

def base_index(c: char) -> int:
    """Index of a base in the order T C A G.

    c: the base.
    returns: its index.
    """
    return match c:
        case 'T': 0
        case 'C': 1
        case 'A': 2
        case _: 3

def analyze(name: str, seq: str) -> str:
    """Describe the longest ORF of a record.

    name: the record id.
    seq: the sequence.
    returns: the output line.
    """
    n = len(seq)
    var best_len = 0
    var best_p = 0
    var best_f = 0
    var best_end = 0
    for f in range(3):
        var p = -1
        var i = f
        while i + 3 <= n:
            codon = seq[i:i + 3]
            if codon == "ATG":
                if p < 0:
                    p = i
            elif codon == "TAA" or codon == "TAG" or codon == "TGA":
                if p >= 0:
                    length = i + 3 - p
                    if length > best_len or (length == best_len and p < best_p):
                        best_len = length
                        best_p = p
                        best_f = f + 1
                        best_end = i + 3
                    p = -1
            i += 3
    if best_len == 0:
        return f"{name}\tnone"
    var aa: list[str] = []
    for j in range(best_p, best_end - 3, 3):
        k = 16 * base_index(seq[j]) + 4 * base_index(seq[j + 1]) + base_index(seq[j + 2])
        aa.append(str(TABLE[k]))
    protein = "".join(aa)
    return f"{name}\t{best_f}\t{best_p + 1}\t{best_end}\t{len(aa)}\t{protein}"

def header_id(line: str) -> str:
    """The id of a header line.

    line: the header line, with its `>`.
    returns: the text up to the first space or tab.
    """
    var out: list[str] = []
    for c in line[1:]:
        if c == ' ' or c == '\t':
            break
        out.append(str(c))
    return "".join(out)

def main():
    """Read FASTA from stdin and print the longest ORF of each record."""
    text = read_file("/dev/stdin").unwrap_or("")
    var have = false
    var cid = ""
    var parts: list[str] = []
    for line in text.split("\n"):
        if len(line) == 0:
            continue
        if line[0] == '>':
            if have:
                print(analyze(cid, "".join(parts)))
            parts.clear()
            cid = header_id(line)
            have = true
        else:
            parts.append(line.trim())
    if have:
        print(analyze(cid, "".join(parts)))
```