```pat
"""Job scheduling: validate, critical path, and a worker simulation."""

def fail(msg: str):
    """Print a validation error and exit with status 2.

    msg: the message.
    """
    print(f"error: {msg}")
    exit(2)

def tokens(line: str) -> list[str]:
    """Split a line on spaces, dropping empty pieces.

    line: the line.
    returns: the tokens.
    """
    return [w for w in line.split(" ") if w != ""]

def is_digit(c: char) -> bool:
    """Test for a decimal digit.

    c: the char.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def is_name(s: str) -> bool:
    """Test for a valid job name.

    s: the text.
    returns: true when non-empty and made of name chars.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = is_digit(c) or (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'
        if not ok:
            return false
    return true

def is_pos(s: str, maxlen: int) -> bool:
    """Test for a positive decimal number of bounded length.

    s: the text.
    maxlen: the maximum digit count.
    returns: true when valid and at least 1.
    """
    if len(s) == 0 or len(s) > maxlen:
        return false
    for c in s:
        if not is_digit(c):
            return false
    return s.parse_int().unwrap_or(0) >= 1

def can_reach(start: int, target: int, blocked: list[bool], deps: list[list[int]]) -> bool:
    """Search for a path along dependencies avoiding blocked nodes.

    start: the first node.
    target: the node to reach.
    blocked: nodes not to pass through.
    deps: dependency lists.
    returns: true when the target is reachable.
    """
    var seen = blocked.clone()
    var stack: list[int] = [start]
    while len(stack) > 0:
        u = stack.pop().unwrap()
        if u == target:
            return true
        if seen[u]:
            continue
        seen[u] = true
        for w in deps[u]:
            stack.append(w)
    return false

def find_cycle(deps: list[list[int]], n: int) -> list[int]:
    """Find the reported cycle, if any.

    deps: sorted dependency lists.
    n: the job count.
    returns: the cycle as nodes starting and ending at s, or empty.
    """
    var path: list[int] = []
    nob = [false for _ in range(n)]
    var s = -1
    for v in range(n):
        if s < 0:
            for w in deps[v]:
                if s < 0 and can_reach(w, v, nob, deps):
                    s = v
    if s < 0:
        return path
    var blocked = [false for _ in range(n)]
    path.append(s)
    var cur = s
    while true:
        var nx = -1
        for w in deps[cur]:
            if nx < 0:
                if w == s:
                    nx = s
                elif (not blocked[w]) and can_reach(w, s, blocked, deps):
                    nx = w
        if nx < 0:
            break
        path.append(nx)
        if nx == s:
            break
        blocked[nx] = true
        cur = nx
    return path

def main() throws IoError:
    """Read the job file and print the analysis and schedule.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    parts = text.split("\n")
    var lines: list[str] = []
    var cnt = len(parts)
    if text.ends_with("\n"):
        cnt = cnt - 1
    for i in range(cnt):
        lines.append(parts[i])
    htoks = tokens(lines[0])
    if len(htoks) != 2 or htoks[0] != "workers" or not is_pos(htoks[1], 3):
        fail("line 1: bad header")
    k = htoks[1].parse_int().unwrap_or(1)

    var names: list[str] = []
    var durs: list[int] = []
    var depn: list[list[str]] = []
    var lnos: list[int] = []
    var index: dict[str, int] = {}
    for li in range(1, len(lines)):
        tk = tokens(lines[li])
        if len(tk) == 0:
            continue
        ln = li + 1
        var ok = len(tk) >= 2 and is_name(tk[0]) and is_pos(tk[1], 9)
        if ok:
            for j in range(2, len(tk)):
                if not is_name(tk[j]):
                    ok = false
        if not ok:
            fail(f"line {ln}: bad job")
        nm = tk[0]
        if nm in index:
            fail(f"line {ln}: duplicate job {nm}")
        index[nm] = len(names)
        names.append(nm)
        durs.append(tk[1].parse_int().unwrap_or(1))
        var ds: list[str] = []
        for j in range(2, len(tk)):
            ds.append(tk[j])
        depn.append(move ds)
        lnos.append(ln)
    n = len(names)
    if n == 0:
        fail("no jobs")
    for i in range(n):
        var seen: set[str] = set()
        ln = lnos[i]
        nm = names[i]
        for d in depn[i]:
            if d == nm:
                fail(f"line {ln}: self dependency {nm}")
            if not (d in index):
                fail(f"line {ln}: unknown dependency {d}")
            if d in seen:
                fail(f"line {ln}: repeated dependency {d}")
            seen.add(d)

    sn = sorted(names)
    var rank: dict[str, int] = {}
    for r, nm in enumerate(sn):
        rank[nm] = r
    var dur = [0 for _ in range(n)]
    var deps: list[list[int]] = []
    var dpt: list[list[int]] = []
    for _ in range(n):
        deps.append([])
        dpt.append([])
    for i in range(n):
        r = rank[names[i]]
        dur[r] = durs[i]
        for d in depn[i]:
            deps[r].append(rank[d])
        deps[r].sort()
    for i in range(n):
        for d in deps[i]:
            dpt[d].append(i)

    cyc = find_cycle(deps, n)
    if len(cyc) > 0:
        cn = " -> ".join([sn[x] for x in cyc])
        fail(f"cycle {cn}")

    var indeg = [len(deps[i]) for i in range(n)]
    var order: list[int] = []
    for i in range(n):
        if indeg[i] == 0:
            order.append(i)
    var head = 0
    while head < len(order):
        u = order[head]
        head += 1
        for x in dpt[u]:
            indeg[x] -= 1
            if indeg[x] == 0:
                order.append(x)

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
    var lfv = [0 for _ in range(n)]
    var pr = [0 for _ in range(n)]
    for kk in range(n - 1, -1, -1):
        u = order[kk]
        var lf = total
        var pm = 0
        var has = false
        for x in dpt[u]:
            v = lfv[x] - dur[x]
            if (not has) or v < lf:
                lf = v
                has = true
            if pr[x] > pm:
                pm = pr[x]
        lfv[u] = lf
        pr[u] = dur[u] + pm
    var slack = [0 for _ in range(n)]
    for i in range(n):
        slack[i] = lfv[i] - ef[i]

    var cp: list[int] = []
    var cur = -1
    for i in range(n):
        if cur < 0 and es[i] == 0 and slack[i] == 0:
            cur = i
    while cur >= 0:
        cp.append(cur)
        var nx = -1
        for x in dpt[cur]:
            if nx < 0 and es[x] == ef[cur] and slack[x] == 0:
                nx = x
        cur = nx
    print(f"critical {total}")
    pathtext = " -> ".join([sn[x] for x in cp])
    print(f"path {pathtext}")
    for i in range(n):
        print(f"job {sn[i]} es {es[i]} ef {ef[i]} slack {slack[i]}")

    var rem = [len(deps[i]) for i in range(n)]
    var readyf = [rem[i] == 0 for i in range(n)]
    var wjob = [-1 for _ in range(k)]
    var wend = [0 for _ in range(k)]
    var busy = [0 for _ in range(k)]
    var st = [0 for _ in range(n)]
    var en = [0 for _ in range(n)]
    var wk = [0 for _ in range(n)]
    var t = 0
    while true:
        for w in range(k):
            if wjob[w] >= 0 and wend[w] == t:
                j = wjob[w]
                wjob[w] = -1
                for x in dpt[j]:
                    rem[x] -= 1
                    if rem[x] == 0:
                        readyf[x] = true
        while true:
            var fw = -1
            for w in range(k):
                if fw < 0 and wjob[w] < 0:
                    fw = w
            if fw < 0:
                break
            var best = -1
            for i in range(n):
                if readyf[i] and (best < 0 or pr[i] > pr[best]):
                    best = i
            if best < 0:
                break
            readyf[best] = false
            wjob[fw] = best
            wend[fw] = t + dur[best]
            st[best] = t
            en[best] = t + dur[best]
            wk[best] = fw + 1
            busy[fw] += dur[best]
        var nt = -1
        for w in range(k):
            if wjob[w] >= 0 and (nt < 0 or wend[w] < nt):
                nt = wend[w]
        if nt < 0:
            break
        t = nt

    var recs: list[(int, int, int)] = []
    var makespan = 0
    for i in range(n):
        recs.append((st[i], wk[i], i))
        if en[i] > makespan:
            makespan = en[i]
    print("schedule")
    for r in sorted(recs):
        i = r[2]
        print(f"{sn[i]} {st[i]} {en[i]} {wk[i]}")
    print(f"makespan {makespan}")
    for w in range(k):
        wn = w + 1
        print(f"worker {wn} busy {busy[w]}")
```