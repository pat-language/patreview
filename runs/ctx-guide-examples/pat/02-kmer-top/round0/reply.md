```pat
"""Count canonical k-mers in DNA lines on stdin and print the N most frequent."""

def decode(code: int, k: int) -> str:
    """Turn a 2-bit packed k-mer into text.

    code: the packed k-mer, A=0 C=1 G=2 T=3, first letter in the high bits.
    k: its length.
    returns: the k-mer string.
    """
    letters = "ACGT"
    var out = ""
    for i in range(k):
        shift = 2 * (k - 1 - i)
        d = (code >> shift) & 3
        out += str(letters[d])
    return out

def main() throws IoError:
    """Read k and N, count canonical k-mers, print the top N.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    head = [w for w in lines[0].trim().split(" ") if w != ""]
    k = head[0].parse_int().unwrap()
    n = head[1].parse_int().unwrap()
    mask = (1 << (2 * k)) - 1
    top_shift = 2 * (k - 1)
    var counts: dict[int, int] = {}
    for idx in range(1, len(lines)):
        line = lines[idx]
        var fwd = 0
        var rc = 0
        var valid = 0
        for c in line:
            var code = -1
            if c == 'A':
                code = 0
            elif c == 'C':
                code = 1
            elif c == 'G':
                code = 2
            elif c == 'T':
                code = 3
            if code < 0:
                fwd = 0
                rc = 0
                valid = 0
                continue
            fwd = ((fwd << 2) | code) & mask
            rc = (rc >> 2) | ((3 - code) << top_shift)
            valid += 1
            if valid >= k:
                canon = min(fwd, rc)
                counts.set(canon, counts.get(canon).unwrap_or(0) + 1)
    ranked = sorted(counts.items(), key = lambda kv: (-kv[1], kv[0]))
    for i, kv in enumerate(ranked):
        if i >= n:
            break
        print(decode(kv[0], k) + "\t" + str(kv[1]))
```