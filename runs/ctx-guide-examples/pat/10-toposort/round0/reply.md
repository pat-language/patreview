```pat
"""Lexicographically smallest topological order of a named directed graph."""

def push(h: var list[int], v: int):
    """Push onto a min-heap.

    h: the heap.
    v: the value.
    """
    h.append(v)
    var i = len(h) - 1
    while i > 0:
        p = (i - 1) / 2
        if h[p] > h[i]:
            h.swap(p, i)
            i = p
        else:
            break

def pop_min(h: var list[int]) -> int:
    """Pop the smallest value of a non-empty min-heap.

    h: the heap.
    returns: the smallest value.
    """
    top = h[0]
    last = h.pop().unwrap()
    if len(h) > 0:
        h[0] = last
        var i = 0
        while true:
            l = 2 * i + 1
            if l >= len(h):
                break
            var m = l
            if l + 1 < len(h) and h[l + 1] < h[l]:
                m = l + 1
            if h[m] < h[i]:
                h.swap(m, i)
                i = m
            else:
                break
    return top

def main() throws IoError:
    """Read the graph, print the smallest topological order or a cycle report.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var ea: list[str] = []
    var eb: list[str] = []
    var nameset: set[str] = set()
    for i, line in enumerate(lines, 1):
        toks = [w for w in line.split(" ") if w != ""]
        if len(toks) >= 3:
            print(f"invalid line {i}")
            exit(2)
        if len(toks) == 1:
            nameset.add(toks[0])
        elif len(toks) == 2:
            nameset.add(toks[0])
            nameset.add(toks[1])
            ea.append(toks[0])
            eb.append(toks[1])
    names = sorted(list(nameset))
    n = len(names)
    var ids: dict[str, int] = {}
    for r, name in enumerate(names):
        ids.set(name, r)
    var adj: list[list[int]] = [[] for _ in range(n)]
    var indeg = [0 for _ in range(n)]
    for k in range(len(ea)):
        u = ids[ea[k]]
        v = ids[eb[k]]
        adj[u].append(v)
        indeg[v] += 1
    var heap: list[int] = []
    for r in range(n):
        if indeg[r] == 0:
            push(heap, r)
    var out: list[str] = []
    while len(heap) > 0:
        u = pop_min(heap)
        out.append(names[u])
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                push(heap, v)
    if len(out) < n:
        print("cycle")
        exit(1)
    if n > 0:
        print("\n".join(out))
```