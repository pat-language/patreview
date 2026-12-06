```pat
"""Connected components with union-find; print component sizes and minimum vertices."""

def find(parent: var list[int], x: int) -> int:
    """Find the root of x with path halving.

    parent: the parent links, changed in place.
    x: the vertex.
    returns: the root.
    """
    var r = x
    while parent[r] != r:
        parent[r] = parent[parent[r]]
        r = parent[r]
    return r

def main() throws IoError:
    """Read the graph and print the components.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    n = lines[0].trim().parse_int().expect("n")
    var parent = [i for i in range(n + 1)]
    for i in range(1, len(lines)):
        f = [w for w in lines[i].split(" ") if w != ""]
        if len(f) < 2:
            continue
        u = f[0].parse_int().unwrap_or(0)
        v = f[1].parse_int().unwrap_or(0)
        if u < 1 or v < 1 or u > n or v > n:
            continue
        a = find(parent, u)
        b = find(parent, v)
        if a < b:
            parent[b] = a
        elif b < a:
            parent[a] = b
    var cnt = [0 for _ in range(n + 1)]
    for v in range(1, n + 1):
        r = find(parent, v)
        cnt[r] += 1
    var codes: list[int] = []
    for v in range(1, n + 1):
        if cnt[v] > 0:
            codes.append((n - cnt[v]) * 1000000 + v)
    codes.sort()
    var out: list[str] = [str(len(codes))]
    for c in codes:
        size = n - c / 1000000
        mn = c % 1000000
        out.append(f"{size}\t{mn}")
    print("\n".join(out))
```