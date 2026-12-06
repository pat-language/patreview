The `sorted` call rejected the tuples, so I now encode each component as one `int` key. Sorting the keys ascending gives size descending, then min ascending.

```pat
"""Connected components of an undirected graph."""

def find(parent: var list[int], x: int) -> int:
    """Find the root of x, compressing the path.

    parent: the union-find parent links.
    x: the vertex.
    returns: the root of x's component.
    """
    var r = x
    while parent[r] != r:
        r = parent[r]
    var c = x
    while parent[c] != r:
        nx = parent[c]
        parent[c] = r
        c = nx
    return r

def main():
    """Read the graph and print the component sizes."""
    n = read_line().unwrap_or("").trim().parse_int().unwrap()
    var parent: list[int] = []
    var sz: list[int] = []
    for i in range(n + 1):
        parent.append(i)
        sz.append(1)
    while true:
        line = read_line().unwrap_or("")
        if line == "":
            break
        parts = line.trim().split(" ")
        u = parts[0].parse_int().unwrap()
        v = parts[1].parse_int().unwrap()
        ru = find(parent, u)
        rv = find(parent, v)
        if ru != rv:
            if ru < rv:
                parent[rv] = ru
                sz[ru] += sz[rv]
            else:
                parent[ru] = rv
                sz[rv] += sz[ru]
    var keys: list[int] = []
    for v in range(1, n + 1):
        if find(parent, v) == v:
            keys.append((n - sz[v]) * (n + 1) + v)
    sorted_keys = sorted(keys)
    print(len(sorted_keys))
    for k in sorted_keys:
        s = n - k / (n + 1)
        m = k % (n + 1)
        print(f"{s}\t{m}")
```