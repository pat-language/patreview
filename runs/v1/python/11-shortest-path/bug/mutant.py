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
                if dt[v] + w == du and (best is None or v > best):
                    best = v
            u = best
            path.append(u)
        out.append(str(dt[s]) + "\t" + " ".join(map(str, path)))
    sys.stdout.write("\n".join(out) + "\n")
main()
