```pat
"""Job scheduling: validate a dependency graph, find the critical path, simulate K workers."""

def fail(msg: str):
    """Print a validation error and exit with status 2.

    msg: the message after `error: `.
    """
    print(f"error: {msg}")
    exit(2)

def toks(line: str) -> list[str]:
    """Split a line into its space-separated tokens.

    line: the text.
    returns: the non-empty tokens.
    """
    return [w for w in line.split(" ") if w != ""]

def is_digits(s: str, maxlen: int) -> bool:
    """Whether s is 1..maxlen decimal digits.

    s: the text.
    maxlen: the longest length allowed.
    returns: true when it matches.
    """
    if len(s) < 1 or len(s) > maxlen:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def is_name(s: str) -> bool:
    """Whether s is a valid job name.

    s: the text.
    returns: true when non-empty and made of A-Za-z0-9_.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def reaches_self(adj: list[list[int]], start: int) -> bool:
    """Whether a node lies on a cycle.

    adj: the dependency lists.
    start: the node.
    returns: true when start is reachable from itself.
    """
    var seen = [false for _ in range(len(adj))]
    var stack: list[int] = adj[start].clone()
    while len(stack) > 0:
        u = stack.pop().unwrap()
        if u == start:
            return true
        if seen[u]:
            continue
        seen[u] = true
        for v in adj[u]:
            stack.append(v)
    return false

def feasible(adj: list[list[int]], w: int, s: int, visited: list[bool]) -> bool:
    """Whether s can be reached from w avoiding visited nodes.

    adj: the dependency lists.
    w: the node to go from.
    s: the target.
    visited: nodes already on the path.
    returns: true when a completion exists.
    """
    var seen = visited.clone()
    seen[w] = true
    var stack = [w]
    while len(stack) > 0:
        u = stack.pop().unwrap()
        for v in adj[u]:
            if v == s:
                return true
            if not seen[v]:
                seen[v] = true
                stack.append(v)
    return false

def main() throws IoError:
    """Read the jobs, validate, and print the plan.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    lines = text.split("\n")
    h = toks(lines[0])
    var k = 1
    if len(h) != 2 or h[0] != "workers" or not is_digits(h[1], 3):
        fail("line 1: bad header")
    else:
        k = h[1].parse_int().unwrap()
        if k < 1:
            fail("line 1: bad header")
    var names: list[str] = []
    var durs: list[int] = []
    var deps: list[list[str]] = []
    var lnos: list[int] = []
    var index: dict[str, int] = {}
    for li in range(1, len(lines)):
        t = toks(lines[li])
        if len(t) == 0:
            continue
        n = li + 1
        var ok = len(t) >= 2 and is_name(t[0]) and is_digits(t[1], 9)
        if ok:
            for j in range(2, len(t)):
                if not is_name(t[j]):
                    ok = false
        if ok:
            if t[1].parse_int().unwrap() < 1:
                ok = false
        if not ok:
            fail(f"line {n}: bad job")
        if t[0] in index:
            fail(f"line {n}: duplicate job {t[0]}")
        index.set(t[0], len(names))
        names.append(t[0])
        durs.append(t[1].parse_int().unwrap())
        deps.append(t[2:])
        lnos.append(n)
    if len(names) == 0:
        fail("no jobs")
    n = len(names)
    for i in range(n):
        for j, d in enumerate(deps[i]):
            if d == names[i]:
                fail(f"line {lnos[i]}: self dependency {names[i]}")
            if d not in index:
                fail(f"line {lnos[i]}: unknown dependency {d}")
            for q in range(j):
                if deps[i][q] == d:
                    fail(f"line {lnos[i]}: repeated dependency {d}")
    var adj: list[list[int]] = []
    var dependents: list[list[int]] = [[] for _ in range(n)]
    for i in range(n):
        var row: list[int] = []
        for d in deps[i]:
            x = index[d]
            row.append(x)
            dependents[x].append(i)
        adj.append(move row)
    # Kahn order
    var indeg = [len(adj[i]) for i in range(n)]
    var order: list[int] = []
    for i in range(n):
        if indeg[i] == 0:
            order.append(i)
    var head = 0
    while head < len(order):
        u = order[head]
        head += 1
        for x in dependents[u]:
            indeg[x] -= 1
            if indeg[x] == 0:
                order.append(x)
    if len(order) < n:
        var sid = -1
        for i in range(n):
            if reaches_self(adj, i):
                if sid == -1 or names[i] < names[sid]:
                    sid = i
        var visited = [false for _ in range(n)]
        visited[sid] = true
        var seq: list[str] = [names[sid]]
        var cur = sid
        while true:
            var cands: list[str] = []
            for d in adj[cur]:
                if d == sid or (not visited[d] and feasible(adj, d, sid, visited)):
                    cands.append(names[d])
            cs = sorted(cands)
            nxt = index[cs[0]]
            seq.append(names[nxt])
            if nxt == sid:
                break
            visited[nxt] = true
            cur = nxt
        route = " -> ".join(seq)
        fail(f"cycle {route}")
    var es = [0 for _ in range(n)]
    var ef = [0 for _ in range(n)]
    var big = 0
    for u in order:
        var e = 0
        for d in adj[u]:
            e = max(e, ef[d])
        es[u] = e
        ef[u] = e + durs[u]
        big = max(big, ef[u])
    var lf = [big for _ in range(n)]
    var prio = [0 for _ in range(n)]
    for idx in range(n - 1, -1, -1):
        u = order[idx]
        var best = big
        var pm = 0
        for x in dependents[u]:
            best = min(best, lf[x] - durs[x])
            pm = max(pm, prio[x])
        lf[u] = best
        prio[u] = durs[u] + pm
    var slack = [0 for _ in range(n)]
    for i in range(n):
        slack[i] = lf[i] - ef[i]
    var cur = -1
    for i in range(n):
        if es[i] == 0 and slack[i] == 0:
            if cur == -1 or names[i] < names[cur]:
                cur = i
    var path: list[str] = [names[cur]]
    while true:
        var bi = -1
        for x in dependents[cur]:
            if slack[x] == 0 and es[x] == ef[cur]:
                if bi == -1 or names[x] < names[bi]:
                    bi = x
        if bi == -1:
            break
        path.append(names[bi])
        cur = bi
    print(f"critical {big}")
    pj = " -> ".join(path)
    print(f"path {pj}")
    for nm in sorted(names):
        i = index[nm]
        print(f"job {nm} es {es[i]} ef {ef[i]} slack {slack[i]}")
    # simulation
    var remaining = [len(adj[i]) for i in range(n)]
    var ready: list[int] = []
    for i in range(n):
        if remaining[i] == 0:
            ready.append(i)
    var wjob = [-1 for _ in range(k)]
    var wend = [0 for _ in range(k)]
    var busy = [0 for _ in range(k)]
    var starts = [0 for _ in range(n)]
    var ends = [0 for _ in range(n)]
    var wrk = [0 for _ in range(n)]
    var t = 0
    while true:
        for w in range(k):
            if wjob[w] != -1 and wend[w] == t:
                for d in dependents[wjob[w]]:
                    remaining[d] -= 1
                    if remaining[d] == 0:
                        ready.append(d)
                wjob[w] = -1
        for w in range(k):
            if wjob[w] == -1 and len(ready) > 0:
                var bp = 0
                for q in range(1, len(ready)):
                    a = ready[q]
                    b = ready[bp]
                    if prio[a] > prio[b] or (prio[a] == prio[b] and names[a] < names[b]):
                        bp = q
                u = ready[bp]
                var nr: list[int] = []
                for q in range(len(ready)):
                    if q != bp:
                        nr.append(ready[q])
                ready = nr
                wjob[w] = u
                wend[w] = t + durs[u]
                busy[w] += durs[u]
                starts[u] = t
                ends[u] = t + durs[u]
                wrk[u] = w + 1
        var nt = -1
        for w in range(k):
            if wjob[w] != -1 and (nt == -1 or wend[w] < nt):
                nt = wend[w]
        if nt == -1:
            break
        t = nt
    var items: list[(int, int, int)] = []
    var makespan = 0
    for i in range(n):
        items.append((starts[i], wrk[i], i))
        makespan = max(makespan, ends[i])
    print("schedule")
    for it in sorted(items):
        u = it[2]
        print(f"{names[u]} {starts[u]} {ends[u]} {wrk[u]}")
    print(f"makespan {makespan}")
    for w in range(k):
        print(f"worker {w + 1} busy {busy[w]}")
```