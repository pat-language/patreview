```pat
"""Shortest paths on a weighted digraph with the lexicographically smallest path."""

INF = 1152921504606846976

def heap_push(h: var list[int], x: int):
    """Push onto a min-heap.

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
    """Pop the minimum of a non-empty min-heap.

    h: the heap.
    returns: the smallest value.
    """
    last = h.pop().unwrap()
    if len(h) == 0:
        return last
    top = h[0]
    h[0] = last
    n = len(h)
    var i = 0
    while true:
        l = 2 * i + 1
        if l >= n:
            break
        var c = l
        if l + 1 < n and h[l + 1] < h[l]:
            c = l + 1
        if h[c] < h[i]:
            h.swap(c, i)
            i = c
        else:
            break
    return top

def main() throws IoError:
    """Read the graph and answer the queries.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    head = lines[0].split(" ")
    n = head[0].trim().parse_int().unwrap()
    m = head[1].trim().parse_int().unwrap()
    var eu: list[int] = []
    var ev: list[int] = []
    var ew: list[int] = []
    var fwd: list[list[int]] = [[] for _ in range(n + 1)]
    var radj: list[list[int]] = [[] for _ in range(n + 1)]
    for i in range(m):
        f = lines[1 + i].split(" ")
        u = f[0].trim().parse_int().unwrap()
        v = f[1].trim().parse_int().unwrap()
        w = f[2].trim().parse_int().unwrap()
        eu.append(u)
        ev.append(v)
        ew.append(w)
        fwd[u].append(i)
        radj[v].append(i)
    q = lines[1 + m].trim().parse_int().unwrap()
    for qi in range(q):
        f = lines[2 + m + qi].split(" ")
        s = f[0].trim().parse_int().unwrap()
        t = f[1].trim().parse_int().unwrap()
        var dist = [INF for _ in range(n + 1)]
        dist[t] = 0
        var heap: list[int] = []
        heap_push(heap, t)
        while len(heap) > 0:
            x = heap_pop(heap)
            d = x / 32768
            v = x % 32768
            if d > dist[v]:
                continue
            for e in radj[v]:
                u = eu[e]
                nd = d + ew[e]
                if nd < dist[u]:
                    dist[u] = nd
                    heap_push(heap, nd * 32768 + u)
        if dist[s] >= INF:
            print("unreachable")
            continue
        var cur = s
        var path = [s]
        while cur != t:
            var best = -1
            for e in fwd[cur]:
                u = ev[e]
                if dist[u] + ew[e] == dist[cur] and (best == -1 or u < best):
                    best = u
            cur = best
            path.append(cur)
        ps = " ".join([str(x) for x in path])
        print(str(dist[s]) + "\t" + ps)
```