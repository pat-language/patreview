Approach: for each query, run Dijkstra from s to get distances, and a reverse Dijkstra from t to get the distance to t from every vertex. An edge u→v with weight w lies on a shortest path to t exactly when dist_t[u] == w + dist_t[v]. Then walk from s, at each step moving to the smallest-numbered v among edges satisfying that condition. Weights are at least 1, so every step strictly decreases dist_t and the walk terminates without cycles.

Only the reverse Dijkstra from t is needed. If dist_t[s] is infinite, print unreachable. Otherwise walk greedily from s. Each step scans the current vertex's out-edges, and since the walk visits each vertex at most once, the total work is O(m).

Self-loops and parallel edges are handled: a self-loop would need w == 0, which can't happen.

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
    INF = float('inf')
    out = []
    cache = {}
    for _ in range(q):
        s = int(data[p]); t = int(data[p+1]); p += 2
        if t in cache:
            dist = cache[t]
        else:
            dist = [INF] * (n + 1)
            dist[t] = 0
            h = [(0, t)]
            while h:
                d, u = heapq.heappop(h)
                if d > dist[u]:
                    continue
                for v, w in radj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        heapq.heappush(h, (nd, v))
            cache[t] = dist
        if dist[s] == INF:
            out.append("unreachable")
            continue
        path = [s]
        cur = s
        while cur != t:
            best = None
            dc = dist[cur]
            for v, w in adj[cur]:
                if dist[v] + w == dc and (best is None or v < best):
                    best = v
            cur = best
            path.append(cur)
        out.append("%d\t%s" % (dist[s], " ".join(map(str, path))))
    sys.stdout.write("\n".join(out) + "\n")

main()
```