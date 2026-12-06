The compiler read `' '` inside the f-string as a `char` literal. The fix is to build the joined path with a double-quoted `" "` on its own line, before the f-string. The rest of the program is unchanged.

```pat
"""Shortest paths with the lexicographically smallest canonical path."""

INF = 4000000000000000000


def ints(line: str) -> list[int]:
    """Parse a line of space-separated integers.

    line: the text.
    returns: the integers.
    """
    return [p.parse_int().unwrap() for p in line.trim().split(" ")]


def heap_push(h: var list[int], x: int):
    """Push a value onto a min-heap.

    h: the heap.
    x: the value.
    """
    h.append(x)
    var i = len(h) - 1
    while i > 0:
        p = (i - 1) / 2
        if h[p] > h[i]:
            h.swap(i, p)
            i = p
        else:
            break


def heap_pop(h: var list[int]) -> int:
    """Pop the smallest value of a non-empty min-heap.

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


def dijkstra(n: int, radj: list[list[int]], eu: list[int], ew: list[int], t: int) -> list[int]:
    """Distances to t from every vertex, over the reversed graph.

    n: the vertex count.
    radj: for each vertex, the indices of its incoming edges.
    eu: edge tails.
    ew: edge weights.
    t: the target.
    returns: the distance of each vertex to t (INF when unreachable).
    """
    var dist = [INF for i in range(n + 1)]
    var heap: list[int] = []
    dist[t] = 0
    heap_push(heap, t)
    while len(heap) > 0:
        x = heap_pop(heap)
        d = x / 32768
        v = x % 32768
        if d > dist[v]:
            continue
        for ei in radj[v]:
            u = eu[ei]
            nd = d + ew[ei]
            if nd < dist[u]:
                dist[u] = nd
                heap_push(heap, nd * 32768 + u)
    return dist


def main():
    """Read the graph and answer the queries."""
    first = ints(read_line().unwrap())
    n = first[0]
    m = first[1]
    var eu: list[int] = []
    var ev: list[int] = []
    var ew: list[int] = []
    var adj: list[list[int]] = []
    var radj: list[list[int]] = []
    for i in range(n + 1):
        var a: list[int] = []
        adj.append(a)
        var b: list[int] = []
        radj.append(b)
    for i in range(m):
        e = ints(read_line().unwrap())
        eu.append(e[0])
        ev.append(e[1])
        ew.append(e[2])
        adj[e[0]].append(i)
        radj[e[1]].append(i)
    q = ints(read_line().unwrap())[0]
    for k in range(q):
        st = ints(read_line().unwrap())
        s = st[0]
        t = st[1]
        dist = dijkstra(n, radj, eu, ew, t)
        if dist[s] >= INF:
            print("unreachable")
            continue
        var cur = s
        var parts = [f"{s}"]
        while cur != t:
            var best = 0
            for ei in adj[cur]:
                u = ev[ei]
                if dist[u] < INF and dist[cur] == ew[ei] + dist[u]:
                    if best == 0 or u < best:
                        best = u
            cur = best
            parts.append(f"{cur}")
        text = " ".join(parts)
        print(f"{dist[s]}\t{text}")
```