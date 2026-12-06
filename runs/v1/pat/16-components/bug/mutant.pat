"""Connected components of an undirected graph."""

def find(parent: var list[int], x: int) -> int:
    """Find the root of a vertex, halving the path as it goes.

    parent: the union-find parent links.
    x: the vertex.
    returns: the root of x's component.
    """
    var cur = x
    while parent[cur] != cur:
        parent[cur] = parent[parent[cur]]
        cur = parent[cur]
    return cur

def main():
    """Read the graph, print component sizes and minimum vertices."""
    var first = read_line().unwrap()
    n = first.trim().parse_int().unwrap()
    var parent: list[int] = []
    for i in range(n + 1):
        parent.append(i)
    while true:
        var line = read_line().unwrap()
        if len(line) == 0:
            break
        t = line.trim()
        if len(t) == 0:
            continue
        parts = t.split(" ")
        u = parts[0].parse_int().unwrap()
        v = parts[1].parse_int().unwrap()
        ra = find(parent, u)
        rb = find(parent, v)
        if ra < rb:
            parent[rb] = ra
        elif rb < ra:
            parent[ra] = rb
    var sizes: list[int] = []
    for i in range(n + 1):
        sizes.append(0)
    for v in range(1, n + 1):
        r = find(parent, v)
        sizes[r] += 1
    var keys: list[int] = []
    for v in range(1, n + 1):
        if parent[v] == v:
            keys.append((n - sizes[v]) * (n + 1) + (n + 1 - v))
    keys.sort()
    print(len(keys))
    for k in keys:
        size = n - k / (n + 1)
        m = k % (n + 1)
        print(f"{size}\t{n + 1 - m}")
