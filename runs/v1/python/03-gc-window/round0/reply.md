Approach: read the whole input, take the first line as W and S, and join the remaining lines into one sequence. Build a prefix sum of GC counts so each window is O(1). Format each fraction with `%.4f`, which is safe since the data never produces exact half-way values.

```python
import sys

def main():
    data = sys.stdin.read().split('\n')
    W, S = map(int, data[0].split())
    seq = ''.join(data[1:]).replace('\r', '')
    L = len(seq)
    pre = [0] * (L + 1)
    for i, ch in enumerate(seq):
        pre[i + 1] = pre[i] + (1 if ch in 'GCgc' else 0)
    out = []
    p = 0
    while p + W <= L:
        gc = (pre[p + W] - pre[p]) / W
        out.append("%d\t%d\t%.4f\n" % (p + 1, p + W, gc))
        p += S
    sys.stdout.write(''.join(out))

main()
```