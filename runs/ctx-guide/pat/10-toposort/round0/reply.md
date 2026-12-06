```pat
"""Lexicographically smallest topological order of a named graph."""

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
    """Pop the smallest value from a non-empty min-heap.

    h: the heap.
    returns: the smallest value.
    """
    top = h[0]
    last = h.pop().unwrap()
    n = len(h)
    if n > 0:
        h[0] = last
        var i = 0
        while true:
            l = 2 * i + 1
            r = l + 1
            var m = i
            if l < n and h[l] < h[m]:
                m = l
            if r < n and h[r] < h[m]:
                m = r
            if m == i:
                break
            h.swap(i, m)
            i = m
    return top

def main() throws IoError:
    """Read the graph and print the order.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    lines = text.split("\n")
    var ids: dict[str, int] = {}
    var ef: list[str] = []
    var et: list[str] = []
    var bad = 0
    for i, line in enumerate(lines, 1):
        toks = [w for w in line.split(" ") if w != ""]
        if len(toks) >= 3:
            bad = i
            break
        for t in toks:
            if not (t in ids):
                ids.set(t, len(ids))
        if len(toks) == 2:
            ef.append(toks[0])
            et.append(toks[1])
    if bad > 0:
        print(f"invalid line {bad}")
        exit(2)
    names = sorted(ids.keys())
    n = len(names)
    var rank: dict[str, int] = {}
    for i, nm in enumerate(names):
        rank.set(nm, i)
    var adj: list[list[int]] = [[] for _ in range(n)]
    var indeg: list[int] = [0 for _ in range(n)]
    for i in range(len(ef)):
        a = rank[ef[i]]
        b = rank[et[i]]
        adj[a].append(b)
        indeg[b] += 1
    var heap: list[int] = []
    for i in range(n):
        if indeg[i] == 0:
            push(heap, i)
    var result: list[str] = []
    while len(heap) > 0:
        u = pop_min(heap)
        result.append(names[u])
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                push(heap, v)
    if len(result) < n:
        print("cycle")
        exit(1)
    for s in result:
        print(s)
```