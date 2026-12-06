I use a union-find structure with path compression and track each root's component size and smallest vertex. The program reads all tokens at once, so stray whitespace doesn't matter. Components are then sorted by size descending and by minimum vertex ascending.

```python
import sys

def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    parent = list(range(n + 1))

    def find(x):
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    size = [1] * (n + 1)
    mn = list(range(n + 1))
    vals = data[1:]
    for i in range(0, len(vals) - 1, 2):
        a = find(int(vals[i]))
        b = find(int(vals[i + 1]))
        if a == b:
            continue
        if size[a] < size[b]:
            a, b = b, a
        parent[b] = a
        size[a] += size[b]
        if mn[b] < mn[a]:
            mn[a] = mn[b]

    comps = []
    for v in range(1, n + 1):
        if parent[v] == v:
            comps.append((-size[v], mn[v]))
    comps.sort()
    out = [str(len(comps))]
    for s, m in comps:
        out.append(f"{-s}\t{m}")
    sys.stdout.write("\n".join(out) + "\n")

main()
```