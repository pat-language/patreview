```pat
"""Shortest paths with the lexicographically smallest canonical path."""

INF = 1000000000000000000

def heap_push(h: var list[int], x: int):
    """Push a value onto a min-heap.

    h: the heap.
    x: the value.
    """
    var i = len(h)
    h.append(x)
    while i > 0:
        p = (i - 1) / 2
        if h[p] > h[i]:
            h.swap(p, i)
            i = p
        else:
            break

def heap_pop(h: var list[int]) -> int:
    """Pop the minimum from a non-empty min-heap.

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
            var c = l
            if l + 1 < len(h) and h[l + 1] < h[l]:
                c = l + 1
            if h[c] < h[i]:
                h.swap(c, i)
                i = c
            else:
                break
    return top

def dijkstra(t: int, n: int, radj: list[list[int]], eu: list[int], ew: list[int]) -> list[int]:
    """Distances to t over the reversed graph.

    t: the target.
    n: vertex count.
    radj: for each vertex, the edge indices entering it.
    eu: edge tails.
    ew: edge weights.
    returns: distance to t for every vertex.
    """
    var dist = [INF for _ in range(n + 1)]
    var h: list[int] = []
    dist[t] = 0
    heap_push(h, t)
    while len(h) > 0:
        key = heap_pop(h)
        d = key / 32768
        v = key % 32768
        if d > dist[v]:
            continue
        for ei in radj[v]:
            u = eu[ei]
            nd = d + ew[ei]
            if nd < dist[u]:
                dist[u] = nd
                heap_push(h, nd * 32768 + u)
    return dist

def main() throws IoError:
    """Read the graph and answer the queries.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    toks = [int(w) for w in text.replace("\n", " ").split(" ") if w != ""]
    var pos = 0
    n = toks[0]
    m = toks[1]
    pos = 2
    var eu: list[int] = []
    var ev: list[int] = []
    var ew: list[int] = []
    var fadj: list[list[int]] = [[] for _ in range(n + 1)]
    var radj: list[list[int]] = [[] for _ in range(n + 1)]
    for i in range(m):
        u = toks[pos]
        v = toks[pos + 1]
        w = toks[pos + 2]
        pos += 3
        eu.append(u)
        ev.append(v)
        ew.append(w)
        fadj[u].append(i)
        radj[v].append(i)
    q = toks[pos]
    pos += 1
    for _ in range(q):
        s = toks[pos]
        t = toks[pos + 1]
        pos += 2
        dist = dijkstra(t, n, radj, eu, ew)
        if dist[s] >= INF:
            print("unreachable")
            continue
        var cur = s
        var path: list[str] = [str(s)]
        while cur != t:
            var best = 0
            for ei in fadj[cur]:
                v = ev[ei]
                if dist[v] < INF and ew[ei] + dist[v] == dist[cur]:
                    if best == 0 or v < best:
                        best = v
            cur = best
            path.append(str(cur))
        sp = " ".join(path)
        d = dist[s]
        print(f"{d}\t{sp}")
```