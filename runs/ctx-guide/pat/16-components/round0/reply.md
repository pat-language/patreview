```pat
"""Connected components with union-find."""

def find(p: var list[int], x: int) -> int:
    """Find the root of x with path halving.

    p: the parent array.
    x: the vertex.
    returns: the root.
    """
    var y = x
    while p[y] != y:
        p[y] = p[p[y]]
        y = p[y]
    return y

def main() throws IoError:
    """Read the graph and print component sizes.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    n = lines[0].trim().parse_int().unwrap()
    var p: list[int] = [i for i in range(n + 1)]
    for idx in range(1, len(lines)):
        line = lines[idx].trim()
        if line == "":
            continue
        parts = [w for w in line.split(" ") if w != ""]
        if len(parts) < 2:
            continue
        u = parts[0].parse_int().unwrap()
        v = parts[1].parse_int().unwrap()
        a = find(p, u)
        b = find(p, v)
        if a < b:
            p[b] = a
        elif b < a:
            p[a] = b
    var sz: list[int] = [0 for _ in range(n + 1)]
    for i in range(1, n + 1):
        r = find(p, i)
        sz[r] += 1
    var comps: list[(int, int)] = []
    for i in range(1, n + 1):
        if p[i] == i:
            comps.append((sz[i], i))
    ranked = sorted(comps, key = lambda t: (-t[0], t[1]))
    print(len(ranked))
    for t in ranked:
        print(f"{t[0]}\t{t[1]}")
```