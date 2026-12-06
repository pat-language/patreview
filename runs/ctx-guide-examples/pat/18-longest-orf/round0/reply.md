```pat
"""Find the longest forward-frame ORF of each FASTA record and print its translation."""

TABLE = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"

def base_index(c: char) -> int:
    """Index of a base in the order T C A G.

    c: the base.
    returns: 0 to 3.
    """
    return match c:
        case 'T': 0
        case 'C': 1
        case 'A': 2
        case _: 3

def translate(codon: str) -> char:
    """Translate one codon.

    codon: three bases.
    returns: the amino acid character.
    """
    k = 16 * base_index(codon[0]) + 4 * base_index(codon[1]) + base_index(codon[2])
    return TABLE[k]

def orf_line(rid: str, s: str) -> str:
    """Build the output line of one record.

    rid: the record id.
    s: the sequence.
    returns: the output line without newline.
    """
    tab = "\t"
    n = len(s)
    var bl = 0
    var bp = 0
    var bf = 0
    var be = 0
    for f in range(3):
        var start = -1
        var i = f
        while i + 3 <= n:
            cod = s[i:i + 3]
            if start < 0:
                if cod == "ATG":
                    start = i
            elif cod == "TAA" or cod == "TAG" or cod == "TGA":
                length = i + 3 - start
                if length > bl or (length == bl and start + 1 < bp):
                    bl = length
                    bp = start + 1
                    bf = f + 1
                    be = i + 3
                start = -1
            i += 3
    if bl == 0:
        return rid + tab + "none"
    var prot = ""
    var j = bp - 1
    while j < be - 3:
        prot += str(translate(s[j:j + 3]))
        j += 3
    aa = len(prot)
    return f"{rid}{tab}{bf}{tab}{bp}{tab}{be}{tab}{aa}{tab}{prot}"

def header_id(line: str) -> str:
    """Extract the id from a header line.

    line: the header, starting with `>`.
    returns: the text up to the first space or tab.
    """
    var out = ""
    var k = 1
    while k < len(line):
        c = line[k]
        if c == ' ' or c == '\t':
            break
        out += str(c)
        k += 1
    return out

def main() throws IoError:
    """Read FASTA from stdin and print the longest ORF per record.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var ids: list[str] = []
    var seqs: list[str] = []
    var have = false
    var cur_id = ""
    var cur = ""
    for line in lines:
        if line.starts_with(">"):
            if have:
                ids.append(cur_id)
                seqs.append(cur)
            have = true
            cur_id = header_id(line)
            cur = ""
        else:
            cur += line.trim()
    if have:
        ids.append(cur_id)
        seqs.append(cur)
    for i in range(len(ids)):
        print(orf_line(ids[i], seqs[i]))
```