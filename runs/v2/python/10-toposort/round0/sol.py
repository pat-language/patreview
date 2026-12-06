import sys
import heapq

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    nodes = set()
    edges = set()
    for i, line in enumerate(lines, 1):
        toks = [t for t in line.split(' ') if t]
        if len(toks) >= 3:
            print("invalid line %d" % i)
            sys.exit(2)
    for line in lines:
        toks = [t for t in line.split(' ') if t]
        if len(toks) == 1:
            nodes.add(toks[0])
        elif len(toks) == 2:
            x, y = toks
            nodes.add(x)
            nodes.add(y)
            edges.add((x, y))
    adj = {n: [] for n in nodes}
    indeg = {n: 0 for n in nodes}
    for x, y in edges:
        adj[x].append(y)
        indeg[y] += 1
    heap = [n for n in nodes if indeg[n] == 0]
    heapq.heapify(heap)
    out = []
    while heap:
        n = heapq.heappop(heap)
        out.append(n)
        for m in adj[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                heapq.heappush(heap, m)
    if len(out) != len(nodes):
        print("cycle")
        sys.exit(1)
    if out:
        sys.stdout.write("\n".join(out) + "\n")
    sys.exit(0)

main()
