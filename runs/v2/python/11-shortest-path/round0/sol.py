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
