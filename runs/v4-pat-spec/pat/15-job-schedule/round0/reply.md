```pat
"""Job scheduling: validation, critical path and a worker simulation."""

from std.io import exit
from std.fs import read_file

def fail(msg: str):
    """Print an error and exit with status 2.

    msg: the message.
    """
    print(f"error: {msg}")
    exit(2)

def is_digits(s: str) -> bool:
    """Whether s is a non-empty run of decimal digits.

    s: the text.
    returns: true if so.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def is_name(s: str) -> bool:
    """Whether s is a valid job name.

    s: the text.
    returns: true if so.
    """
    if len(s) == 0:
        return false
    for c in s:
        var good = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z')
        good = good or (c >= '0' and c <= '9') or c == '_'
        if not good:
            return false
    return true

def tokens(line: str) -> list[str]:
    """Split a line on spaces, dropping empty pieces.

    line: the line.
    returns: the tokens.
    """
    var out: list[str] = []
    for p in line.split(" "):
        if len(p) > 0:
            out.append(p)
    return out

def reach_from(deps: list[list[int]], start: int, target: int, blocked: list[bool]) -> bool:
    """Whether target is reachable from start through unblocked nodes.

    deps: the dependency lists.
    start: the first node.
    target: the node to reach.
    blocked: nodes that may not be entered.
    returns: true if reachable.
    """
    var seen = blocked.clone()
    var stack: list[int] = [start]
    seen[start] = true
    while len(stack) > 0:
        var v = stack.pop().unwrap()
        if v == target:
            return true
        for w in deps[v]:
            if w == target:
                return true
            if not seen[w]:
                seen[w] = true
                stack.append(w)
    return false

def main():
    """Read the jobs, validate, and print the plan."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    var h = tokens(lines[0])
    if len(h) != 2 or h[0] != "workers" or not is_digits(h[1]) or len(h[1]) > 3:
        fail("line 1: bad header")
    var k = h[1].parse_int().unwrap()
    if k < 1:
        fail("line 1: bad header")

    var names: list[str] = []
    var durs: list[int] = []
    var depn: list[list[str]] = []
    var lineno: list[int] = []
    var idx: dict[str, int] = {}
    for i in range(1, len(lines)):
        var t = tokens(lines[i])
        if len(t) == 0:
            continue
        var ok = len(t) >= 2 and is_name(t[0]) and is_digits(t[1]) and len(t[1]) <= 9
        if ok:
            if t[1].parse_int().unwrap() < 1:
                ok = false
            for j in range(2, len(t)):
                if not is_name(t[j]):
                    ok = false
        if not ok:
            fail(f"line {i + 1}: bad job")
        if idx.contains(t[0]):
            fail(f"line {i + 1}: duplicate job {t[0]}")
        idx.set(t[0], len(names))
        names.append(t[0])
        durs.append(t[1].parse_int().unwrap())
        var ds: list[str] = []
        for j in range(2, len(t)):
            ds.append(t[j])
        depn.append(move ds)
        lineno.append(i + 1)
    var n = len(names)
    if n == 0:
        fail("no jobs")

    var deps: list[list[int]] = []
    for i in range(n):
        var seen: set[str] = set()
        var di: list[int] = []
        for d in depn[i]:
            if d == names[i]:
                fail(f"line {lineno[i]}: self dependency {d}")
            if not idx.contains(d):
                fail(f"line {lineno[i]}: unknown dependency {d}")
            if seen.contains(d):
                fail(f"line {lineno[i]}: repeated dependency {d}")
            seen.add(d)
            di.append(idx.get(d).unwrap())
        deps.append(move di)

    var users: list[list[int]] = []
    for i in range(n):
        var empty: list[int] = []
        users.append(move empty)
    for i in range(n):
        for d in deps[i]:
            users[d].append(i)

    var rem = [0 for i in range(n)]
    var q: list[int] = []
    for i in range(n):
        rem[i] = len(deps[i])
        if rem[i] == 0:
            q.append(i)
    var order: list[int] = []
    var qi = 0
    while qi < len(q):
        var v = q[qi]
        qi += 1
        order.append(v)
        for u in users[v]:
            rem[u] -= 1
            if rem[u] == 0:
                q.append(u)

    if len(order) < n:
        var none_b = [false for i in range(n)]
        var onc: list[bool] = []
        for v in range(n):
            var c = false
            for w in deps[v]:
                if reach_from(deps, w, v, none_b):
                    c = true
            onc.append(c)
        var s = -1
        for v in range(n):
            if onc[v] and (s < 0 or names[v] < names[s]):
                s = v
        var path: list[int] = [s]
        var vis = none_b.clone()
        vis[s] = true
        var cur = s
        var done = false
        while not done:
            var best = -1
            var closes = false
            for d in deps[cur]:
                if d == s:
                    closes = true
                else:
                    if not vis[d] and reach_from(deps, d, s, vis):
                        if best < 0 or names[d] < names[best]:
                            best = d
            if closes:
                done = true
            else:
                vis[best] = true
                path.append(best)
                cur = best
        var parts: list[str] = []
        for p in path:
            parts.append(names[p])
        parts.append(names[s])
        fail("cycle " + " -> ".join(parts))

    var es = [0 for i in range(n)]
    var ef = [0 for i in range(n)]
    var big = 0
    for v in order:
        var m = 0
        for d in deps[v]:
            if ef[d] > m:
                m = ef[d]
        es[v] = m
        ef[v] = m + durs[v]
        if ef[v] > big:
            big = ef[v]
    var lf = [0 for i in range(n)]
    var pr = [0 for i in range(n)]
    for kk in range(n - 1, -1, -1):
        var v = order[kk]
        if len(users[v]) == 0:
            lf[v] = big
            pr[v] = durs[v]
        else:
            var bl = lf[users[v][0]] - durs[users[v][0]]
            var bp = 0
            for u in users[v]:
                var x = lf[u] - durs[u]
                if x < bl:
                    bl = x
                if pr[u] > bp:
                    bp = pr[u]
            lf[v] = bl
            pr[v] = durs[v] + bp

    var cp: list[str] = []
    var cc = -1
    for v in range(n):
        if es[v] == 0 and lf[v] == ef[v] and (cc < 0 or names[v] < names[cc]):
            cc = v
    while cc >= 0:
        cp.append(names[cc])
        var nx = -1
        for u in users[cc]:
            if lf[u] == ef[u] and es[u] == ef[cc] and (nx < 0 or names[u] < names[nx]):
                nx = u
        cc = nx
    print(f"critical {big}")
    print("path " + " -> ".join(cp))
    var sn = sorted(names)
    for nm in sn:
        var i = idx.get(nm).unwrap()
        var sl = lf[i] - ef[i]
        print(f"job {nm} es {es[i]} ef {ef[i]} slack {sl}")

    var remd = [0 for i in range(n)]
    var ready: list[int] = []
    for i in range(n):
        remd[i] = len(deps[i])
        if remd[i] == 0:
            ready.append(i)
    var wfree = [true for i in range(k)]
    var wbusy = [0 for i in range(k)]
    var running: list[int] = []
    var start = [0 for i in range(n)]
    var endt = [0 for i in range(n)]
    var wk = [0 for i in range(n)]
    var t = 0
    while true:
        var still: list[int] = []
        for v in running:
            if endt[v] == t:
                wfree[wk[v]] = true
                for u in users[v]:
                    remd[u] -= 1
                    if remd[u] == 0:
                        ready.append(u)
            else:
                still.append(v)
        running = move still
        while len(ready) > 0:
            var w = -1
            for j in range(k):
                if wfree[j] and w < 0:
                    w = j
            if w < 0:
                break
            var bi = 0
            for j in range(len(ready)):
                var a = ready[j]
                var b = ready[bi]
                if pr[a] > pr[b] or (pr[a] == pr[b] and names[a] < names[b]):
                    bi = j
            var job = ready[bi]
            ready.swap(bi, len(ready) - 1)
            ready.pop()
            wfree[w] = false
            wk[job] = w
            start[job] = t
            endt[job] = t + durs[job]
            wbusy[w] += durs[job]
            running.append(job)
        if len(running) == 0:
            break
        var nt = endt[running[0]]
        for v in running:
            if endt[v] < nt:
                nt = endt[v]
        t = nt

    var rows: list[tuple[int, int, int]] = []
    var mk = 0
    for i in range(n):
        rows.append((start[i], wk[i], i))
        if endt[i] > mk:
            mk = endt[i]
    var srt = sorted(rows)
    print("schedule")
    for r in srt:
        var i = r[2]
        var st = start[i]
        var en = endt[i]
        var wn = wk[i] + 1
        print(f"{names[i]} {st} {en} {wn}")
    print(f"makespan {mk}")
    for w in range(k):
        var wb = wbusy[w]
        print(f"worker {w + 1} busy {wb}")
```