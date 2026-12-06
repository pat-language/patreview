import re
import sys
from collections import deque

NAME = re.compile(r"[A-Za-z0-9_]+")
NUM = re.compile(r"[0-9]{1,9}")


def fail(msg):
    sys.stdout.write(f"error: {msg}\n")
    sys.exit(2)


def parse(lines):
    head = lines[0].split() if lines else []
    if (len(head) != 2 or head[0] != "workers" or not re.fullmatch(r"[0-9]{1,3}", head[1])
            or int(head[1]) == 0):
        fail("line 1: bad header")
    jobs = []   # (line number, name, duration, deps)
    seen = set()
    for no, line in enumerate(lines[1:], 2):
        toks = line.split()
        if not toks:
            continue
        if (len(toks) < 2 or not NAME.fullmatch(toks[0]) or not NUM.fullmatch(toks[1])
                or int(toks[1]) == 0 or not all(NAME.fullmatch(d) for d in toks[2:])):
            fail(f"line {no}: bad job")
        if toks[0] in seen:
            fail(f"line {no}: duplicate job {toks[0]}")
        seen.add(toks[0])
        jobs.append((no, toks[0], int(toks[1]), toks[2:]))
    if not jobs:
        fail("no jobs")
    for no, name, _, deps in jobs:
        for i, d in enumerate(deps):
            if d == name:
                fail(f"line {no}: self dependency {name}")
            if d not in seen:
                fail(f"line {no}: unknown dependency {d}")
            if d in deps[:i]:
                fail(f"line {no}: repeated dependency {d}")
    return int(head[1]), jobs


def topo_order(names, deps, dependents):
    indeg = {n: len(deps[n]) for n in names}
    queue = deque(sorted(n for n in names if indeg[n] == 0))
    order = []
    while queue:
        n = queue.popleft()
        order.append(n)
        for x in dependents[n]:
            indeg[x] -= 1
            if indeg[x] == 0:
                queue.append(x)
    return order


def report_cycle(names, deps, left):
    def reaches(src, dst, avoid):
        seen, stack = set(avoid), [src]
        while stack:
            v = stack.pop()
            if v == dst:
                return True
            if v in seen:
                continue
            seen.add(v)
            stack.extend(deps[v])
        return False

    s = min(v for v in sorted(left) if any(reaches(d, v, ()) for d in deps[v]))
    path, visited = [s], {s}

    def dfs(v):
        for w in sorted(deps[v]):
            if w == s:
                return True
            if w not in visited:
                visited.add(w)
                path.append(w)
                if dfs(w):
                    return True
                path.pop()
        return False

    dfs(s)
    fail("cycle " + " -> ".join(path + [s]))


def main():
    sys.setrecursionlimit(10000)
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    k, jobs = parse(lines)
    names = [j[1] for j in jobs]
    dur = {j[1]: j[2] for j in jobs}
    deps = {j[1]: j[3] for j in jobs}
    dependents = {n: [] for n in names}
    for n in names:
        for d in deps[n]:
            dependents[d].append(n)
    order = topo_order(names, deps, dependents)
    if len(order) < len(names):
        report_cycle(names, deps, set(names) - set(order))

    es, ef = {}, {}
    for n in order:
        es[n] = max((ef[d] for d in deps[n]), default=0)
        ef[n] = es[n] + dur[n]
    length = max(ef.values())
    lf, prio = {}, {}
    for n in reversed(order):
        lf[n] = min((lf[x] - dur[x] for x in dependents[n]), default=length)
        prio[n] = dur[n] + max((prio[x] for x in dependents[n]), default=0)
    slack = {n: lf[n] - ef[n] for n in names}
    cur = min(n for n in names if es[n] == 0 and slack[n] == 0)
    path = [cur]
    while ef[cur] < length:
        cur = min(x for x in dependents[cur] if slack[x] == 0 and es[x] == ef[cur])
        path.append(cur)

    out = [f"critical {length}", "path " + " -> ".join(path)]
    for n in sorted(names):
        out.append(f"job {n} es {es[n]} ef {ef[n]} slack {slack[n]}")

    remaining = {n: len(deps[n]) for n in names}
    ready = {n for n in names if remaining[n] == 0}
    free = list(range(1, k + 1))
    running = []        # (end, worker, name)
    done = []           # (start, worker, name, end)
    busy = [0] * (k + 1)
    t = 0
    while ready or running:
        for item in [r for r in running if r[0] == t]:
            running.remove(item)
            free.append(item[1])
            for x in dependents[item[2]]:
                remaining[x] -= 1
                if remaining[x] == 0:
                    ready.add(x)
        free.sort()
        while free and ready:
            n = min(ready, key=lambda j: (-prio[j], j))
            ready.remove(n)
            w = free.pop(0)
            running.append((t + dur[n], w, n))
            done.append((t, w, n, t + dur[n]))
            busy[w] += dur[n]
        if running:
            t = min(r[0] for r in running)
    out.append("schedule")
    for start, w, n, end in sorted(done):
        out.append(f"{n} {start} {end} {w}")
    out.append(f"makespan {max(d[3] for d in done)}")
    for w in range(1, k + 1):
        out.append(f"worker {w} busy {busy[w]}")
    sys.stdout.write("".join(l + "\n" for l in out))


main()
