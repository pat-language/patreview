```pat
"""Connected components of an undirected graph."""

def find(p: var list[int], x: int) -> int:
    """Find the root of x with path halving.

    p: the parent array.
    x: the vertex.
    returns: the root of x's component.
    """
    var r = x
    while p[r] != r:
        p[r] = p[p[r]]
        r = p[r]
    return r

def main():
    """Read the graph, print the component sizes."""
    var first = read_line().unwrap_or("").trim()
    var n = int(first)
    var parent = [i for i in range(n + 1)]
    while true:
        var line = read_line().unwrap_or("").trim()
        if line == "":
            break
        var parts = line.split(" ")
        var u = parts[0].parse_int().unwrap()
        var v = parts[1].parse_int().unwrap()
        var a = find(parent, u)
        var b = find(parent, v)
        if a != b:
            parent[a] = b
    var size = [0 for i in range(n + 1)]
    var mn = [0 for i in range(n + 1)]
    for v in range(1, n + 1):
        var r = find(parent, v)
        size[r] += 1
        if mn[r] == 0:
            mn[r] = v
    var items: list[tuple[int, int]] = []
    for v in range(1, n + 1):
        if size[v] > 0:
            items.append((-size[v], mn[v]))
    items.sort()
    print(len(items))
    for t in items:
        print(f"{-t[0]}\t{t[1]}")
```