For each query, run Dijkstra from s, then walk the path greedily. Walking forward needs distances to t, so I compute the distance to t on the reversed graph instead. With dt[v] as the distance from v to t, the walk from s moves to the smallest-numbered neighbor v among edges u→v with w + dt[v] == dt[u]. Weights are positive, so this walk terminates, and it picks the lexicographically smallest path. Self-loops never satisfy the condition because w > 0.

For each query:
1. Run Dijkstra from t on the reversed graph to get dt.
2. If dt[s] is infinite, print `unreachable`.
3. Otherwise walk from s: at each vertex u, scan its outgoing edges and take the minimum v with dt[v] + w == dt[u], until u == t.

The walk costs at most the sum of out-degrees along the path, which is at most m. With q ≤ 10 this is fast enough.

```python
import sys, heapq
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    p = 2
    adj = [[] for _ in range(n + 1)]
    radj = [[] for _ in range(n + 1)]
    for _ in range(m):
        u = int(data[p]); v = int(data[p+1]); w = int(data[p+2]); p += 3
        adj[u].append((v, w))
        radj[v].append((u, w))
    q = int(data[p]); p += 1
    out = []
    INF = float('inf')
    for _ in range(q):
        s = int(data[p]); t = int(data[p+1]); p += 2
        dt = [INF] * (n + 1)
        dt[t] = 0
        h = [(0, t)]
        while h:
            d, u = heapq.heappop(h)
            if d > dt[u]:
                continue
            for v, w in radj[u]:
                nd = d + w
                if nd < dt[v]:
                    dt[v] = nd
                    heapq.heappush(h, (nd, v))
        if dt[s] == INF:
            out.append("unreachable")
            continue
        path = [s]
        u = s
        while u != t:
            best = None
            du = dt[u]
            for v, w in adj[u]:
                if dt[v] + w == du and (best is None or v < best):
                    best = v
            u = best
            path.append(u)
        out.append(str(dt[s]) + "\t" + " ".join(map(str, path)))
    sys.stdout.write("\n".join(out) + "\n")
main()
```