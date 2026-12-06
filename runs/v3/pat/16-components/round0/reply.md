```pat
"""Connected components of an undirected graph via union-find."""

def find(p: var list[int], x: int) -> int:
    """Find the root of x, compressing the path.

    p: the parent links.
    x: the vertex.
    returns: the root of x's component.
    """
    var r = x
    while p[r] != r:
        r = p[r]
    var c = x
    while p[c] != r:
        nxt = p[c]
        p[c] = r
        c = nxt
    return r

def main():
    """Read the graph and print component sizes."""
    first = read_line().unwrap_or("").trim()
    n = first.parse_int().unwrap()
    var parent: list[int] = [i for i in range(n + 1)]
    var size: list[int] = [1 for i in range(n + 1)]
    var mn: list[int] = [i for i in range(n + 1)]
    while true:
        line = read_line().unwrap_or("").trim()
        if len(line) == 0:
            break
        parts = line.split(" ")
        u = parts[0].parse_int().unwrap()
        v = parts[1].parse_int().unwrap()
        ru = find(parent, u)
        rv = find(parent, v)
        if ru != rv:
            parent[ru] = rv
            size[rv] = size[rv] + size[ru]
            mn[rv] = min(mn[rv], mn[ru])
    var res: list[tuple[int, int]] = []
    for v in range(1, n + 1):
        if find(parent, v) == v:
            res.append((-size[v], mn[v]))
    res.sort()
    print(len(res))
    for a, b in res:
        print(f"{-a}\t{b}")
```