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

    for i in range(1, len(data), 2):
        a, b = find(int(data[i])), find(int(data[i + 1]))
        if a != b:
            if a < b:
                parent[b] = a
            else:
                parent[a] = b
    size = {}
    low = {}
    for v in range(1, n + 1):
        r = find(v)
        size[r] = size.get(r, 0) + 1
        if r not in low:
            low[r] = v
    comps = sorted(((size[r], low[r]) for r in size), key=lambda x: (-x[0], x[1]))
    out = [f"{len(comps)}\n"] + [f"{s}\t{m}\n" for s, m in comps]
    sys.stdout.write("".join(out))


main()
