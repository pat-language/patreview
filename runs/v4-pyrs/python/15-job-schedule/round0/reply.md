```python
import sys, re, heapq
def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if data.endswith('\n'):
        lines.pop()
    def err(m):
        print("error: " + m)
        sys.exit(2)
    nm = re.compile(r'[A-Za-z0-9_]+')
    dg = re.compile(r'[0-9]+')
    def fm(p, s):
        return re.fullmatch(p, s, re.ASCII) is not None
    if not lines:
        err("line 1: bad header")
    h = [t for t in lines[0].split(' ') if t]
    if not (len(h) == 2 and h[0] == "workers" and fm(r'[0-9]{1,3}', h[1]) and int(h[1]) >= 1):
        err("line 1: bad header")
    K = int(h[1])
    jobs = []  # (lineno,name,dur,deps)
    names = set()
    for i in range(1, len(lines)):
        toks = [t for t in lines[i].split(' ') if t]
        if not toks:
            continue
        N = i + 1
        ok = len(toks) >= 2 and fm(nm.pattern, toks[0]) and fm(r'[0-9]{1,9}', toks[1]) and int(toks[1]) >= 1 \
            and all(fm(nm.pattern, d) for d in toks[2:])
        if not ok:
            err("line %d: bad job" % N)
        if toks[0] in names:
            err("line %d: duplicate job %s" % (N, toks[0]))
        names.add(toks[0])
        jobs.append((N, toks[0], int(toks[1]), toks[2:]))
    if not jobs:
        err("no jobs")
    for N, n, d, deps in jobs:
        seen = set()
        for x in deps:
            if x == n:
                err("line %d: self dependency %s" % (N, n))
            if x not in names:
                err("line %d: unknown dependency %s" % (N, x))
            if x in seen:
                err("line %d: repeated dependency %s" % (N, x))
            seen.add(x)
    dur = {n: d for _, n, d, _ in jobs}
    deps = {n: ds for _, n, _, ds in jobs}
    users = {n: [] for n in names}
    for n in names:
        for x in deps[n]:
            users[x].append(n)

    def reach(src, target, blocked):
        # can we get from src to target via deps avoiding blocked (target allowed)
        st = [src]
        seen = {src}
        while st:
            c = st.pop()
            for x in deps[c]:
                if x == target:
                    return True
                if x not in seen and x not in blocked:
                    seen.add(x)
                    st.append(x)
        return False
    oncyc = [n for n in names if reach(n, n, set())]
    if oncyc:
        s = min(oncyc)
        path = [s]
        vis = {s}
        cur = s
        while True:
            c = sorted(deps[cur])
            if s in c:
                path.append(s)
                break
            for x in c:
                if x in vis:
                    continue
                if reach(x, s, vis | {x}):
                    path.append(x)
                    vis.add(x)
                    cur = x
                    break
        err("cycle " + " -> ".join(path))
    # topo
    cnt = {n: len(deps[n]) for n in names}
    order = []
    q = [n for n in names if cnt[n] == 0]
    while q:
        c = q.pop()
        order.append(c)
        for u in users[c]:
            cnt[u] -= 1
            if cnt[u] == 0:
                q.append(u)
    ES = {}
    EF = {}
    for n in order:
        ES[n] = max([EF[x] for x in deps[n]], default=0)
        EF[n] = ES[n] + dur[n]
    L = max(EF.values())
    LF = {}
    pr = {}
    for n in reversed(order):
        LF[n] = min([LF[u] - dur[u] for u in users[n]], default=L)
        pr[n] = dur[n] + max([pr[u] for u in users[n]], default=0)
    slack = {n: LF[n] - EF[n] for n in names}
    starts = [n for n in names if not deps[n] and slack[n] == 0]
    cur = min(starts)
    path = [cur]
    while EF[cur] != L:
        c = [u for u in users[cur] if slack[u] == 0 and ES[u] == EF[cur]]
        cur = min(c)
        path.append(cur)
    out = ["critical %d" % L, "path " + " -> ".join(path)]
    for n in sorted(names):
        out.append("job %s es %d ef %d slack %d" % (n, ES[n], EF[n], slack[n]))
    # simulate
    rem = {n: len(deps[n]) for n in names}
    ready = [n for n in names if rem[n] == 0]
    free = list(range(1, K + 1))
    running = []  # (end, worker, name)
    times = [0]
    tset = {0}
    res = []
    busy = [0] * (K + 1)
    while times:
        t = heapq.heappop(times)
        tset.discard(t)
        still = []
        for e, w, n in running:
            if e == t:
                free.append(w)
                for u in users[n]:
                    rem[u] -= 1
                    if rem[u] == 0:
                        ready.append(u)
            else:
                still.append((e, w, n))
        running = still
        free.sort()
        while free and ready:
            b = min(ready, key=lambda n: (-pr[n], n))
            ready.remove(b)
            w = free.pop(0)
            e = t + dur[b]
            running.append((e, w, b))
            res.append((t, w, b, e))
            busy[w] += dur[b]
            if e not in tset:
                tset.add(e)
                heapq.heappush(times, e)
    res.sort(key=lambda r: (r[0], r[1]))
    out.append("schedule")
    for t, w, b, e in res:
        out.append("%s %d %d %d" % (b, t, e, w))
    out.append("makespan %d" % max(r[3] for r in res))
    for w in range(1, K + 1):
        out.append("worker %d busy %d" % (w, busy[w]))
    print("\n".join(out))
main()
```