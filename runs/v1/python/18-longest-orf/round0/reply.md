```python
import sys

def main():
    table = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
    idx = {'T': 0, 'C': 1, 'A': 2, 'G': 3}
    stops = {"TAA", "TAG", "TGA"}
    records = []
    for line in sys.stdin.read().split("\n"):
        line = line.rstrip("\r")
        if line.startswith(">"):
            h = line[1:]
            cut = len(h)
            for ch in (" ", "\t"):
                k = h.find(ch)
                if k != -1 and k < cut:
                    cut = k
            records.append([h[:cut], []])
        elif line.strip() and records:
            records[-1][1].append(line.strip())
    out = []
    for rid, parts in records:
        seq = "".join(parts)
        n = len(seq)
        best = None  # (length, p, frame, s)
        for f in range(3):
            start = None
            i = f
            while i + 3 <= n:
                c = seq[i:i + 3]
                if start is None:
                    if c == "ATG":
                        start = i
                elif c in stops:
                    pass
                if start is not None and c in stops:
                    length = i + 3 - start
                    if best is None or length > best[0] or (length == best[0] and start < best[1]):
                        best = (length, start, f + 1, i)
                    start = None
                i += 3
        if best is None:
            out.append(rid + "\tnone")
        else:
            length, p, f, s = best
            prot = []
            for j in range(p, s, 3):
                c = seq[j:j + 3]
                prot.append(table[16 * idx[c[0]] + 4 * idx[c[1]] + idx[c[2]]])
            out.append("%s\t%d\t%d\t%d\t%d\t%s" % (rid, f, p + 1, s + 3, (s - p) // 3, "".join(prot)))
    if out:
        sys.stdout.write("\n".join(out) + "\n")

main()
```