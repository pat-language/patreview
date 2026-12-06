"""Job scheduling: validate, critical path, simulate on K workers."""

def fail(msg: str):
    """Print an error and exit with status 2.

    msg: the message after `error: `.
    """
    print(f"error: {msg}")
    exit(2)

def toks(line: str) -> list[str]:
    """Split a line on spaces, dropping empty tokens.

    line: the line.
    returns: the tokens.
    """
    return [w for w in line.split(" ") if w != ""]

def is_name(s: str) -> bool:
    """Tell whether s is a valid name.

    s: the token.
    returns: true when non-empty and made of A-Za-z0-9_.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def is_num(s: str, maxlen: int) -> bool:
    """Tell whether s is 1..maxlen decimal digits with value at least 1.

    s: the token.
    maxlen: the maximal length.
    returns: the verdict.
    """
    if len(s) == 0 or len(s) > maxlen:
        return false
    var nz = false
    for c in s:
        if c < '0' or c > '9':
            return false
        if c != '0':
            nz = true
    return nz

def reach(v: int, s: int, deps: list[list[int]], onpath: list[bool]) -> bool:
    """Tell whether s is reachable from v avoiding the nodes on the path.

    v: the start node.
    s: the target.
    deps: dependency lists.
    onpath: blocked nodes.
    returns: the verdict.
    """
    n = len(deps)
    var seen = [false for _ in range(n)]
    var stack = [v]
    seen[v] = true
    while len(stack) > 0:
        u = stack.pop().unwrap()
        if u == s:
            return true
        for d in deps[u]:
            if d == s:
                return true
            if not seen[d] and not onpath[d]:
                seen[d] = true
                stack.append(d)
    return false

def main() throws IoError:
    """Read the jobs and print the analysis.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) == 0:
        fail("line 1: bad header")
    h = toks(lines[0])
    if len(h) != 2 or h[0] != "workers" or not is_num(h[1], 3):
        fail("line 1: bad header")
    k = h[1].parse_int().unwrap()
    var names: list[str] = []
    var durs: list[int] = []
    var depl: list[list[str]] = []
    var lnos: list[int] = []
    var nameset: set[str] = set()
    for i in range(1, len(lines)):
        t = toks(lines[i])
        if len(t) == 0:
            continue
        var ok = is_name(t[0]) and len(t) >= 2 and is_num(t[1], 9)
        if ok:
            for j in range(2, len(t)):
                if not is_name(t[j]):
                    ok = false
        if not ok:
            fail(f"line {i + 1}: bad job")
        if t[0] in nameset:
            fail(f"line {i + 1}: duplicate job {t[0]}")
        nameset.add(t[0])
        names.append(t[0])
        durs.append(t[1].parse_int().unwrap())
        depl.append(t[2:])
        lnos.append(i + 1)
    if len(names) == 0:
        fail("no jobs")
    for i in range(len(names)):
        var seen: set[str] = set()
        for d in depl[i]:
            if d == names[i]:
                fail(f"line {lnos[i]}: self dependency {d}")
            if d not in nameset:
                fail(f"line {lnos[i]}: unknown dependency {d}")
            if d in seen:
                fail(f"line {lnos[i]}: repeated dependency {d}")
            seen.add(d)
    n = len(names)
    snames = sorted(names)
    var idx: dict[str, int] = {}
    for i, nm in enumerate(snames):
        idx[nm] = i
    var dur = [0 for _ in range(n)]
    var deps: list[list[int]] = [[] for _ in range(n)]
    var users: list[list[int]] = [[] for _ in range(n)]
    for i in range(n):
        a = idx[names[i]]
        dur[a] = durs[i]
        var ds: list[int] = []
        for d in depl[i]:
            ds.append(idx[d])
        ds.sort()
        for b in ds:
            users[b].append(a)
        deps[a] = ds.clone()
    # topological order
    var indeg = [len(deps[i]) for i in range(n)]
    var order: list[int] = []
    for i in range(n):
        if indeg[i] == 0:
            order.append(i)
    var head = 0
    while head < len(order):
        u = order[head]
        head += 1
        for x in users[u]:
            indeg[x] -= 1
            if indeg[x] == 0:
                order.append(x)
    if len(order) < n:
        var s = -1
        for v in range(n):
            if indeg[v] > 0:
                var blocked = [false for _ in range(n)]
                # v on a cycle iff v reachable from a dependency of v
                var found = false
                for d in deps[v]:
                    if reach(d, v, deps, blocked):
                        found = true
                        break
                if found:
                    s = v
                    break
        var onpath = [false for _ in range(n)]
        onpath[s] = true
        var path = [s]
        var cur = s
        var closed = false
        while not closed:
            var nxt = -1
            for d in deps[cur]:
                if d == s:
                    closed = true
                    break
                if not onpath[d] and reach(d, s, deps, onpath):
                    nxt = d
                    break
            if closed:
                break
            onpath[nxt] = true
            path.append(nxt)
            cur = nxt
        var parts = [snames[p] for p in path]
        parts.append(snames[s])
        fail("cycle " + " -> ".join(parts))
    var es = [0 for _ in range(n)]
    var ef = [0 for _ in range(n)]
    var total = 0
    for u in order:
        var m = 0
        for d in deps[u]:
            if ef[d] > m:
                m = ef[d]
        es[u] = m
        ef[u] = m + dur[u]
        if ef[u] > total:
            total = ef[u]
    var lf = [total for _ in range(n)]
    var prio = [0 for _ in range(n)]
    for oi in range(n - 1, -1, -1):
        u = order[oi]
        var best = 0
        for x in users[u]:
            if lf[x] - dur[x] < lf[u]:
                lf[u] = lf[x] - dur[x]
            if prio[x] > best:
                best = prio[x]
        prio[u] = dur[u] + best
    var out: list[str] = []
    out.append(f"critical {total}")
    var cp: list[str] = []
    var c = -1
    for i in range(n):
        if es[i] == 0 and lf[i] == ef[i]:
            c = i
            break
    cp.append(snames[c])
    while ef[c] < total:
        var nx = -1
        for x in users[c]:
            if lf[x] == ef[x] and es[x] == ef[c]:
                if nx < 0 or x < nx:
                    nx = x
        c = nx
        cp.append(snames[c])
    out.append("path " + " -> ".join(cp))
    for i in range(n):
        out.append(f"job {snames[i]} es {es[i]} ef {ef[i]} slack {lf[i] - ef[i]}")
    # simulation
    var rem = [len(deps[i]) for i in range(n)]
    var ready: list[int] = []
    for i in range(n):
        if rem[i] == 0:
            ready.append(i)
    var wend = [-1 for _ in range(k)]
    var wjob = [-1 for _ in range(k)]
    var wbusy = [0 for _ in range(k)]
    var starts = [0 for _ in range(n)]
    var ends = [0 for _ in range(n)]
    var wk = [0 for _ in range(n)]
    var t = 0
    var makespan = 0
    while true:
        for w in range(k):
            if wend[w] == t:
                u = wjob[w]
                wend[w] = -1
                wjob[w] = -1
                for x in users[u]:
                    rem[x] -= 1
                    if rem[x] == 0:
                        ready.append(x)
        while len(ready) > 0:
            var fw = -1
            for w in range(k):
                if wend[w] < 0:
                    fw = w
                    break
            if fw < 0:
                break
            var bi = 0
            for r in range(1, len(ready)):
                a = ready[r]
                b = ready[bi]
                if prio[a] > prio[b] or (prio[a] == prio[b] and a < b):
                    bi = r
            j = ready[bi]
            ready.swap(bi, len(ready) - 1)
            ready.pop()
            starts[j] = t
            ends[j] = t + dur[j]
            wk[j] = fw
            wend[fw] = t + dur[j]
            wjob[fw] = j
            wbusy[fw] += dur[j]
            if ends[j] > makespan:
                makespan = ends[j]
        var nt = -1
        for w in range(k):
            if wend[w] >= 0 and (nt < 0 or wend[w] < nt):
                nt = wend[w]
        if nt < 0:
            break
        t = nt
    var keys = [(starts[i], wk[i], i) for i in range(n)]
    keys.sort()
    out.append("schedule")
    for key in keys:
        i = key[2]
        out.append(f"{snames[i]} {starts[i]} {ends[i]} {wk[i] + 1}")
    out.append(f"makespan {makespan}")
    for w in range(k):
        out.append(f"worker {w + 1} busy {wbusy[w]}")
    print("\n".join(out))
