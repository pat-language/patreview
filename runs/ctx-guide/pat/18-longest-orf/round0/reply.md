```pat
"""Longest open reading frame in the forward frames of each FASTA record."""

TABLE = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"

def ci(c: char) -> int:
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

def process(id: str, seq: str):
    """Find and print the longest ORF of one record.

    id: the record id.
    seq: the sequence.
    """
    cs = list(seq)
    n = len(cs)
    var best_len = 0
    var best_start = 0
    var best_end = 0
    var best_frame = 0
    for f in range(0, 3):
        var start = -1
        var q = f
        while q + 3 <= n:
            idx = 16 * ci(cs[q]) + 4 * ci(cs[q + 1]) + ci(cs[q + 2])
            t = TABLE[idx]
            if t == '*':
                if start >= 0:
                    length = q + 3 - start
                    if length > best_len or (length == best_len and start < best_start):
                        best_len = length
                        best_start = start
                        best_end = q + 3
                        best_frame = f + 1
                    start = -1
            elif t == 'M' and start < 0 and idx == 35:
                start = q
            q += 3
    if best_len == 0:
        print(f"{id}\tnone")
        return
    var protein = ""
    var q = best_start
    while q < best_end - 3:
        idx = 16 * ci(cs[q]) + 4 * ci(cs[q + 1]) + ci(cs[q + 2])
        protein += TABLE[idx]
        q += 3
    aa = (best_end - 3 - best_start) / 3
    print(f"{id}\t{best_frame}\t{best_start + 1}\t{best_end}\t{aa}\t{protein}")

def header_id(line: str) -> str:
    """Extract the id from a header line.

    line: the header line including `>`.
    returns: text up to the first space or tab.
    """
    var out = ""
    var i = 1
    while i < len(line):
        c = line[i]
        if c == ' ' or c == '\t':
            break
        out += str(c)
        i += 1
    return out

def main() throws IoError:
    """Read FASTA from stdin and print the longest ORF per record.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var have = false
    var id = ""
    var seq = ""
    for raw in lines:
        line = raw.trim()
        if len(line) == 0:
            continue
        if line.starts_with(">"):
            if have:
                process(id, seq)
            have = true
            id = header_id(line)
            seq = ""
        else:
            seq += line
    if have:
        process(id, seq)
```