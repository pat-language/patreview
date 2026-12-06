import sys

TABLE = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
IDX = {"T": 0, "C": 1, "A": 2, "G": 3}
STOPS = {"TAA", "TAG", "TGA"}


def translate(s):
    return "".join(TABLE[16 * IDX[s[i]] + 4 * IDX[s[i + 1]] + IDX[s[i + 2]]] for i in range(0, len(s), 3))


def longest(seq):
    best = None  # (length, -start, frame, start0, stop0)
    for f in range(3):
        open_at = None
        for i in range(f, len(seq) - 2, 3):
            c = seq[i:i + 3]
            if c in STOPS:
                if open_at is not None:
                    length = i + 3 - open_at
                    key = (length, -open_at)
                    if best is None or key > best[:2]:
                        best = (length, -open_at, f + 1, open_at, i)
                    open_at = None
            elif c == "ATG" and open_at is None:
                open_at = i
    return best


def main():
    records = []
    for line in sys.stdin.read().split("\n"):
        if line == "":
            continue
        if line.startswith(">"):
            rid = line[1:].replace("\t", " ").split(" ")[0]
            records.append([rid, []])
        else:
            records[-1][1].append(line)
    out = []
    for rid, parts in records:
        seq = "".join(parts)
        b = longest(seq)
        if b is None:
            out.append(f"{rid}\tnone\n")
        else:
            _, _, frame, p, s = b
            prot = translate(seq[p:s])
            out.append(f"{rid}\t{frame}\t{p + 1}\t{s + 3}\t{len(prot)}\t{prot}\n")
    sys.stdout.write("".join(out))


main()
