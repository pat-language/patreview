```python
import sys

def isnum(s):
    return 1 <= len(s) <= 9 and all(c in '0123456789' for c in s)

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    def err(n, m):
        print("error line %d: %s" % (n, m))
        sys.exit(2)
    if not lines:
        err(1, "bad header")
    h = [x for x in lines[0].split(' ') if x]
    if len(h) != 2 or h[0] != 'counters' or not all(c in 'RV' for c in h[1]):
        err(1, "bad header")
    kinds = h[1]
    nc = len(kinds)
    custs = []
    ids = set()
    prevT = None
    idch = set('abcdefghijklmnopqrstuvwxyz0123456789')
    for i in range(1, len(lines)):
        ln = i + 1
        tk = [x for x in lines[i].split(' ') if x]
        if len(tk) != 5:
            err(ln, "bad fields")
        T, ID, S, C, P = tk
        if not (isnum(T) and ID and all(c in idch for c in ID) and isnum(S)
                and int(S) >= 1 and C in ('vip', 'reg') and isnum(P) and int(P) >= 1):
            err(ln, "bad fields")
        if ID in ids:
            err(ln, "duplicate id " + ID)
        T = int(T)
        if prevT is not None and T < prevT:
            err(ln, "unsorted arrival")
        prevT = T
        ids.add(ID)
        custs.append((T, ID, int(S), C == 'vip', int(P)))
    out = []
    endt = [None] * nc
    who = [None] * nc
    cnt = [0] * nc
    busy = [0] * nc
    waiting = []
    ai = 0
    n = len(custs)
    served = 0
    aband = 0
    waitsum = 0
    maxq = 0
    last = 0
    while ai < n or waiting or any(e is not None for e in endt):
        cands = []
        if ai < n:
            cands.append(custs[ai][0])
        cands += [e for e in endt if e is not None]
        cands += [custs[w][0] + custs[w][4] for w in waiting]
        t = min(cands)
        last = t
        for c in range(nc):
            if endt[c] == t:
                out.append("%d depart %s %d" % (t, custs[who[c]][1], c + 1))
                endt[c] = None
                who[c] = None
        nw = []
        for w in waiting:
            if custs[w][0] + custs[w][4] == t:
                out.append("%d abandon %s" % (t, custs[w][1]))
                aband += 1
            else:
                nw.append(w)
        waiting = nw
        while ai < n and custs[ai][0] == t:
            out.append("%d arrive %s" % (t, custs[ai][1]))
            waiting.append(ai)
            ai += 1
        order = [w for w in waiting if custs[w][3]] + [w for w in waiting if not custs[w][3]]
        started = set()
        for w in order:
            ch = -1
            if custs[w][3]:
                for c in range(nc):
                    if endt[c] is None and kinds[c] == 'V':
                        ch = c
                        break
            if ch < 0:
                for c in range(nc):
                    if endt[c] is None and kinds[c] == 'R':
                        ch = c
                        break
            if ch < 0:
                continue
            endt[ch] = t + custs[w][2]
            who[ch] = w
            cnt[ch] += 1
            busy[ch] += custs[w][2]
            served += 1
            waitsum += t - custs[w][0]
            started.add(w)
            out.append("%d start %s %d" % (t, custs[w][1], ch + 1))
        waiting = [w for w in waiting if w not in started]
        maxq = max(maxq, len(waiting))
    out.append("served %d" % served)
    out.append("abandoned %d" % aband)
    if served:
        q = (waitsum * 200 + served) // (2 * served)
        out.append("mean wait %d.%02d" % (q // 100, q % 100))
    else:
        out.append("mean wait -")
    out.append("max queue %d" % maxq)
    out.append("end %d" % last)
    for c in range(nc):
        out.append("counter %d %s served %d busy %d" % (c + 1, kinds[c], cnt[c], busy[c]))
    sys.stdout.write("\n".join(out) + "\n")

main()
```