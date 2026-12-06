```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    parent = list(range(n + 1))

    def find(x):
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    vals = data[1:]
    for i in range(0, len(vals) - 1, 2):
        a = find(int(vals[i]))
        b = find(int(vals[i + 1]))
        if a != b:
            parent[a] = b

    size = {}
    mn = {}
    for v in range(1, n + 1):
        r = find(v)
        if r in size:
            size[r] += 1
        else:
            size[r] = 1
            mn[r] = v  # v ascending, so first seen is min
    comps = sorted((-size[r], mn[r]) for r in size)
    out = [str(len(comps))]
    for s, m in comps:
        out.append("%d\t%d" % (-s, m))
    sys.stdout.write("\n".join(out) + "\n")

main()
```