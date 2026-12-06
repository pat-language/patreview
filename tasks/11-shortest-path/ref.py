import heapq
import sys

INF = float("inf")


def main():
    data = sys.stdin.buffer.read().split()
    it = iter(data)
    n, m = int(next(it)), int(next(it))
    adj = [[] for _ in range(n + 1)]
    radj = [[] for _ in range(n + 1)]
    for _ in range(m):
        u, v, w = int(next(it)), int(next(it)), int(next(it))
        adj[u].append((v, w))
        radj[v].append((u, w))
    q = int(next(it))
    out = []
    cache = {}
    for _ in range(q):
        s, t = int(next(it)), int(next(it))
        if t not in cache:
            # distances from every vertex to t
            dist = [INF] * (n + 1)
            dist[t] = 0
            heap = [(0, t)]
            while heap:
                d, x = heapq.heappop(heap)
                if d > dist[x]:
                    continue
                for y, w in radj[x]:
                    nd = d + w
                    if nd < dist[y]:
                        dist[y] = nd
                        heapq.heappush(heap, (nd, y))
            cache[t] = dist
        dist = cache[t]
        if dist[s] == INF:
            out.append("unreachable\n")
            continue
        path = [s]
        u = s
        while u != t:
            best = None
            for v, w in adj[u]:
                if dist[v] + w == dist[u] and (best is None or v < best):
                    best = v
            path.append(best)
            u = best
        out.append(f"{dist[s]}\t{' '.join(map(str, path))}\n")
    sys.stdout.write("".join(out))


main()
