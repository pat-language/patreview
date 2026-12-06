```pat
"""Shortest paths with the lexicographically smallest canonical path."""

INF = 1000000000000000

def heap_push(h: var list[int], x: int):
    """Push a value onto a binary min-heap.

    h: the heap.
    x: the value.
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

def heap_pop(h: var list[int]) -> int:
    """Pop the smallest value of a non-empty heap.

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
            h.swap(m, i)
            i = m
    return top

def dijkstra(radj: list[list[int]], n: int, t: int) -> list[int]:
    """Distances to t over reversed edges.

    radj: reversed adjacency, entries other * 1048576 + weight.
    n: the vertex count.
    t: the target.
    returns: distance from each vertex to t (INF if none).
    """
    var dist = [INF for i in range(n + 1)]
    var h: list[int] = []
    dist[t] = 0
    heap_push(h, t)
    while len(h) > 0:
        x = heap_pop(h)
        d = x / 32768
        u = x % 32768
        if d > dist[u]:
            continue
        for e in radj[u]:
            v = e / 1048576
            w = e % 1048576
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heap_push(h, nd * 32768 + v)
    return dist

def read_ints() -> list[int]:
    """Read one line of integers from stdin.

    returns: the integers.
    """
    line = read_line().unwrap()
    var out: list[int] = []
    for tok in line.trim().split(" "):
        if len(tok) > 0:
            out.append(tok.parse_int().unwrap())
    return out

def main():
    """Read the graph and answer the queries."""
    nm = read_ints()
    n = nm[0]
    m = nm[1]
    var adj: list[list[int]] = []
    var radj: list[list[int]] = []
    for i in range(n + 1):
        adj.append([])
        radj.append([])
    for i in range(m):
        e = read_ints()
        adj[e[0]].append(e[1] * 1048576 + e[2])
        radj[e[1]].append(e[0] * 1048576 + e[2])
    q = read_ints()[0]
    for k in range(q):
        st = read_ints()
        s = st[0]
        t = st[1]
        dist = dijkstra(radj, n, t)
        if dist[s] >= INF:
            print("unreachable")
            continue
        var parts: list[str] = [f"{s}"]
        var cur = s
        while cur != t:
            var best = INF
            for e in adj[cur]:
                v = e / 1048576
                w = e % 1048576
                if dist[v] < INF and w + dist[v] == dist[cur] and v < best:
                    best = v
            cur = best
            parts.append(f"{cur}")
        joined = " ".join(parts)
        d = dist[s]
        print(f"{d}\t{joined}")
```