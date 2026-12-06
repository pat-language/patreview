import heapq
import sys


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    succ = {}
    indeg = {}
    for no, line in enumerate(lines, 1):
        toks = [t for t in line.split(" ") if t]
        if not toks:
            continue
        if len(toks) > 2:
            print(f"invalid line {no}")
            sys.exit(2)
        for t in toks:
            if t not in succ:
                succ[t] = []
                indeg[t] = 0
        if len(toks) == 2:
            x, y = toks
            succ[x].append(y)
            indeg[y] += 1
    heap = [v for v, d in indeg.items() if d == 0]
    heapq.heapify(heap)
    order = []
    while heap:
        v = heapq.heappop(heap)
        order.append(v)
        for w in succ[v]:
            indeg[w] -= 1
            if indeg[w] == 0:
                heapq.heappush(heap, w)
    if len(order) != len(succ):
        print("cycle")
        sys.exit(1)
    sys.stdout.write("".join(v + "\n" for v in order))


main()
