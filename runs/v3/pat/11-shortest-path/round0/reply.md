```pat
"""Shortest paths with a canonical lexicographically smallest path."""

INF = 1000000000000000000

def push(h: var list[int], x: int):
    """Push onto a min-heap.

    h: the heap.
    x: the key.
    """
    h.append(x)
    var i = len(h) - 1
    while i > 0:
        p = (i - 1) / 2
        if h[p] > h[i]:
            h.swap(p, i)
            i = p
        else:
            break

def pop(h: var list[int]) -> int:
    """Pop the minimum of a non-empty min-heap.

    h: the heap.
    returns: the smallest key.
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

def dijkstra(t: int, n: int, rs: list[int], rv: list[int], rw: list[int]) -> list[int]:
    """Distances to t over the reversed graph.

    t: the target.
    n: the vertex count.
    rs: reverse CSR starts.
    rv: reverse neighbours.
    rw: reverse weights.
    returns: the distance to t of every vertex.
    """
    var dist = [INF for i in range(n + 1)]
    var h: list[int] = []
    dist[t] = 0
    push(h, t)
    while len(h) > 0:
        x = pop(h)
        d = x / 32768
        v = x % 32768
        if d > dist[v]:
            continue
        for k in range(rs[v], rs[v + 1]):
            u = rv[k]
            nd = d + rw[k]
            if nd < dist[u]:
                dist[u] = nd
                push(h, nd * 32768 + u)
    return dist

def main():
    """Read the graph and answer the queries."""
    var toks: list[int] = []
    while true:
        line = read_line().unwrap_or("").trim()
        if len(line) == 0:
            break
        for p in line.split(" "):
            if len(p) > 0:
                toks.append(p.parse_int().unwrap())
    n = toks[0]
    m = toks[1]
    var fs = [0 for i in range(n + 2)]
    var rs = [0 for i in range(n + 2)]
    for e in range(m):
        u = toks[2 + 3 * e]
        v = toks[3 + 3 * e]
        fs[u + 1] += 1
        rs[v + 1] += 1
    for i in range(1, n + 2):
        fs[i] += fs[i - 1]
        rs[i] += rs[i - 1]
    var fv = [0 for i in range(m)]
    var fw = [0 for i in range(m)]
    var rv = [0 for i in range(m)]
    var rw = [0 for i in range(m)]
    var fp = fs.clone()
    var rp = rs.clone()
    for e in range(m):
        u = toks[2 + 3 * e]
        v = toks[3 + 3 * e]
        w = toks[4 + 3 * e]
        fv[fp[u]] = v
        fw[fp[u]] = w
        fp[u] += 1
        rv[rp[v]] = u
        rw[rp[v]] = w
        rp[v] += 1
    base = 2 + 3 * m
    q = toks[base]
    for qi in range(q):
        s = toks[base + 1 + 2 * qi]
        t = toks[base + 2 + 2 * qi]
        dist = dijkstra(t, n, rs, rv, rw)
        if dist[s] >= INF:
            print("unreachable")
            continue
        var parts = [f"{s}"]
        var cur = s
        while cur != t:
            var best = n + 1
            for k in range(fs[cur], fs[cur + 1]):
                v = fv[k]
                if dist[v] < INF and fw[k] + dist[v] == dist[cur] and v < best:
                    best = v
            cur = best
            parts.append(f"{cur}")
        d = dist[s]
        print(f"{d}\t" + " ".join(parts))
```