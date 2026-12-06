```pat
"""Lexicographically smallest topological order."""

def push(h: var list[int], v: int):
    """Push a value onto a min-heap.

    h: the heap.
    v: the value.
    """
    h.append(v)
    var i = len(h) - 1
    while i > 0:
        var p = (i - 1) / 2
        if h[p] > h[i]:
            h.swap(p, i)
            i = p
        else:
            break

def pop(h: var list[int]) -> int:
    """Pop the smallest value of a non-empty min-heap.

    h: the heap.
    returns: the smallest value.
    """
    var top = h[0]
    var last = h.pop().unwrap()
    if len(h) > 0:
        h[0] = last
        var i = 0
        var n = len(h)
        while true:
            var l = 2 * i + 1
            var r = l + 1
            var m = i
            if l < n and h[l] < h[m]:
                m = l
            if r < n and h[r] < h[m]:
                m = r
            if m == i:
                break
            h.swap(m, i)
            i = m
    return top

def main():
    """Read the graph and print the smallest topological order."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    var toks: list[list[str]] = []
    var lineno = 0
    for line in lines:
        lineno += 1
        var parts: list[str] = []
        for p in line.split(" "):
            if len(p) > 0:
                parts.append(p)
        if len(parts) > 2:
            print(f"invalid line {lineno}")
            exit(2)
        if len(parts) > 0:
            toks.append(move parts)
    var seen: set[str] = set()
    var names: list[str] = []
    for t in toks:
        for s in t:
            if not seen.contains(s):
                seen.add(s)
                names.append(s)
    var sn = sorted(names)
    var n = len(sn)
    var idx: dict[str, int] = {}
    for i in range(n):
        idx.set(sn[i], i)
    var adj: list[list[int]] = [[] for i in range(n)]
    var indeg: list[int] = [0 for i in range(n)]
    for t in toks:
        if len(t) == 2:
            var a = idx[t[0]]
            var b = idx[t[1]]
            adj[a].append(b)
            indeg[b] += 1
    var h: list[int] = []
    for i in range(n):
        if indeg[i] == 0:
            push(h, i)
    var out: list[int] = []
    while len(h) > 0:
        u = pop(h)
        out.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                push(h, v)
    if len(out) < n:
        print("cycle")
        exit(1)
    for u in out:
        print(sn[u])
```