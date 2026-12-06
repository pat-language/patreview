```python
import sys

def main():
    table = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
    idx = {'T': 0, 'C': 1, 'A': 2, 'G': 3}
    records = []
    for line in sys.stdin.read().split("\n"):
        line = line.rstrip("\r")
        if line.startswith(">"):
            h = line[1:]
            n = len(h)
            for i, ch in enumerate(h):
                if ch in " \t":
                    n = i
                    break
            records.append([h[:n], []])
        elif line and records:
            records[-1][1].append(line)
    out = []
    for rid, parts in records:
        seq = "".join(parts)
        best = None  # (length, p, frame, s)
        for f in range(3):
            start = None
            for i in range(f, len(seq) - 2, 3):
                c = seq[i:i + 3]
                if c == "ATG":
                    if start is None:
                        start = i
                elif c in ("TAA", "TAG", "TGA"):
                    if start is not None:
                        length = i + 3 - start
                        cand = (length, start, f, i)
                        if best is None or length > best[0] or (length == best[0] and start < best[1]):
                            best = cand
                    start = None
        if best is None:
            out.append(rid + "\tnone")
        else:
            length, p, f, s = best
            prot = "".join(
                table[16 * idx[seq[j]] + 4 * idx[seq[j + 1]] + idx[seq[j + 2]]]
                for j in range(p, s, 3)
            )
            out.append("%s\t%d\t%d\t%d\t%d\t%s" % (rid, f + 1, p + 1, s + 3, len(prot), prot))
    sys.stdout.write("".join(l + "\n" for l in out))

main()
```