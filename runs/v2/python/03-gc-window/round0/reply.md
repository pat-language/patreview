Use prefix sums for GC counts, then format each window's fraction with 4 decimals. The task guarantees no exact half-way values, so ordinary float formatting is safe.

```python
import sys

def main():
    data = sys.stdin.read().split("\n")
    w, s = map(int, data[0].split())
    seq = "".join(line.strip() for line in data[1:])
    L = len(seq)
    pre = [0] * (L + 1)
    for i, ch in enumerate(seq):
        pre[i + 1] = pre[i] + (1 if ch in "GCgc" else 0)
    out = []
    p = 0
    while p + w <= L:
        gc = pre[p + w] - pre[p]
        out.append("%d\t%d\t%.4f" % (p + 1, p + w, gc / w))
        p += s
    if out:
        sys.stdout.write("\n".join(out) + "\n")

main()
```