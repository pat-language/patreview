Approach: for each line, split on N into ACGT-only segments, slide a window of length k over each segment, canonicalize with the reverse complement, and count with a Counter. Then sort by count descending and k-mer ascending, and print the top N.

Windows are taken per segment, so a window never spans an N or a line break. Segments shorter than k contribute nothing.

```python
import sys
from collections import Counter

def main():
    data = sys.stdin.read().split("\n")
    first = data[0].split()
    k = int(first[0])
    n = int(first[1])
    tr = str.maketrans("ACGT", "TGCA")
    cnt = Counter()
    for line in data[1:]:
        line = line.strip()
        if not line:
            continue
        for seg in line.split("N"):
            L = len(seg)
            if L < k:
                continue
            for i in range(L - k + 1):
                w = seg[i:i + k]
                rc = w.translate(tr)[::-1]
                cnt[w if w <= rc else rc] += 1
    items = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))
    out = [f"{km}\t{c}\n" for km, c in items[:n]]
    sys.stdout.write("".join(out))

main()
```