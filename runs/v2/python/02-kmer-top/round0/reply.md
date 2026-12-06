Approach: for each line, split on `N` into runs of pure ACGT, slide a window of length `k` over each run, and count canonical forms in a dictionary. Then sort by count descending and k-mer ascending, and print the top N.

```python
import sys
from collections import Counter

def main():
    data = sys.stdin.read().split('\n')
    k, n = map(int, data[0].split())
    tbl = str.maketrans('ACGT', 'TGCA')
    cnt = Counter()
    lines = data[1:]
    for line in lines:
        line = line.strip()
        for seg in line.split('N'):
            L = len(seg)
            if L < k:
                continue
            for i in range(L - k + 1):
                s = seg[i:i + k]
                r = s.translate(tbl)[::-1]
                cnt[s if s <= r else r] += 1
    items = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[:n]
    out = ''.join(f"{a}\t{b}\n" for a, b in items)
    sys.stdout.write(out)

main()
```