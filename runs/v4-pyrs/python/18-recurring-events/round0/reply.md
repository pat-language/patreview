```python
import sys, re, bisect
from datetime import date

DRE = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}')
TRE = re.compile(r'[0-9]{2}:[0-9]{2}')
NRE = re.compile(r'[A-Za-z0-9_]+')
WD = {'MO': 0, 'TU': 1, 'WE': 2, 'TH': 3, 'FR': 4, 'SA': 5, 'SU': 6}
END = date(2100, 12, 31).toordinal()


def pdate(t):
    if not DRE.fullmatch(t):
        return None
    y, m, d = int(t[:4]), int(t[5:7]), int(t[8:])
    if y < 1900 or y > 2100:
        return None
    try:
        return date(y, m, d).toordinal()
    except ValueError:
        return None


def ptime(t):
    if not TRE.fullmatch(t):
        return None
    h, m = int(t[:2]), int(t[3:])
    if h > 23 or m > 59:
        return None
    return h * 60 + m


def pnum(t, hi):
    if not re.fullmatch(r'[1-9][0-9]*', t):
        return None
    v = int(t)
    return v if v <= hi else None


def pdays(t):
    parts = t.split(',')
    s = set()
    for p in parts:
        if p not in WD or p in s:
            return None
        s.add(p)
    return {WD[p] for p in s}


def gen(d0, rule, days, lim_kind, lim):
    last = END
    cnt = 10 ** 9
    if lim_kind == 'until':
        last = min(last, lim)
    elif lim_kind == 'count':
        cnt = lim
    res = []
    if rule is None:
        return [d0]
    if rule in ('daily', 'weekly'):
        d = d0
        while d <= last and len(res) < cnt:
            if rule == 'daily' or (d - 1) % 7 in days:
                res.append(d)
            d += 1
    elif rule == 'monthly':
        dd = date.fromordinal(d0)
        y, m, day = dd.year, dd.month, dd.day
        while len(res) < cnt:
            try:
                o = date(y, m, day).toordinal()
                if o > last:
                    break
                res.append(o)
            except ValueError:
                if date(y, m, 1).toordinal() > last:
                    break
            m += 1
            if m > 12:
                m = 1
                y += 1
            if y > 2100:
                break
    else:
        dd = date.fromordinal(d0)
        y = dd.year
        while y <= 2100 and len(res) < cnt:
            try:
                o = date(y, dd.month, dd.day).toordinal()
                if o > last:
                    break
                res.append(o)
            except ValueError:
                pass
            y += 1
    return res


def fmt(m):
    d, t = divmod(m, 1440)
    return "%s %02d:%02d" % (date.fromordinal(d).isoformat(), t // 60, t % 60)


def main():
    lines = sys.stdin.read().split('\n')
    out = []
    events = {}
    bad = False
    for ln, line in enumerate(lines, 1):
        tk = line.split()
        if not tk:
            continue

        def rej(msg):
            out.append("line %d: %s" % (ln, msg))
            return True
        c = tk[0]
        n = len(tk)
        if c == 'event':
            ok = n == 5 or (n == 8 and tk[5] in ('daily', 'monthly', 'yearly')) or (n == 9 and tk[5] == 'weekly')
            if ok and n > 5 and tk[-2] not in ('count', 'until'):
                ok = False
        elif c in ('cancel', 'agenda'):
            ok = n == 3
        elif c == 'conflicts':
            ok = n == 2
        else:
            ok = False
        if not ok:
            bad = rej("bad command")
            continue
        if c == 'event':
            name = tk[1]
            if not NRE.fullmatch(name):
                bad = rej("bad name " + name); continue
            d0 = pdate(tk[2])
            if d0 is None:
                bad = rej("bad date " + tk[2]); continue
            tm = ptime(tk[3])
            if tm is None:
                bad = rej("bad time " + tk[3]); continue
            dur = pnum(tk[4], 10080)
            if dur is None:
                bad = rej("bad duration " + tk[4]); continue
            rule = None
            days = None
            lk = None
            lim = None
            if n > 5:
                rule = tk[5]
                if rule == 'weekly':
                    days = pdays(tk[6])
                    if days is None:
                        bad = rej("bad days " + tk[6]); continue
                lk = tk[-2]
                if lk == 'count':
                    lim = pnum(tk[-1], 9999)
                    if lim is None:
                        bad = rej("bad count " + tk[-1]); continue
                else:
                    lim = pdate(tk[-1])
                    if lim is None:
                        bad = rej("bad date " + tk[-1]); continue
            if name in events:
                bad = rej("duplicate event " + name); continue
            if lk == 'until' and lim < d0:
                bad = rej("until before start"); continue
            events[name] = (tm, dur, gen(d0, rule, days, lk, lim))
        elif c == 'cancel':
            name = tk[1]
            if not NRE.fullmatch(name):
                bad = rej("bad name " + name); continue
            d = pdate(tk[2])
            if d is None:
                bad = rej("bad date " + tk[2]); continue
            if name not in events:
                bad = rej("unknown event " + name); continue
            L = events[name][2]
            i = bisect.bisect_left(L, d)
            if i >= len(L) or L[i] != d:
                bad = rej("no occurrence %s %s" % (name, tk[2])); continue
            L.pop(i)
        elif c == 'agenda':
            a = pdate(tk[1])
            if a is None:
                bad = rej("bad date " + tk[1]); continue
            b = pdate(tk[2])
            if b is None:
                bad = rej("bad date " + tk[2]); continue
            if a > b:
                bad = rej("bad range"); continue
            res = []
            for name, (tm, dur, L) in events.items():
                i = bisect.bisect_left(L, a)
                j = bisect.bisect_right(L, b)
                for d in L[i:j]:
                    s = d * 1440 + tm
                    res.append((s, name, s + dur))
            res.sort()
            out.append("agenda %s %s: %d" % (tk[1], tk[2], len(res)))
            for s, name, e in res:
                out.append("%s %s %s" % (fmt(s), fmt(e), name))
        else:
            d = pdate(tk[1])
            if d is None:
                bad = rej("bad date " + tk[1]); continue
            lo = d * 1440
            hi = lo + 1440
            act = []
            for name, (tm, dur, L) in events.items():
                i = bisect.bisect_left(L, d - 8)
                j = bisect.bisect_right(L, d)
                for x in L[i:j]:
                    s = x * 1440 + tm
                    if s < hi and s + dur > lo:
                        act.append((s, name, s + dur))
            act.sort()
            pairs = []
            for i in range(len(act)):
                s1, n1, e1 = act[i]
                for j in range(i + 1, len(act)):
                    s2, n2, e2 = act[j]
                    if s2 >= e1:
                        break
                    pairs.append("%s %s overlaps %s %s" % (fmt(s1), n1, fmt(s2), n2))
            out.append("conflicts %s: %d" % (tk[1], len(pairs)))
            out.extend(pairs)
    sys.stdout.write("".join(x + "\n" for x in out))
    sys.exit(1 if bad else 0)


main()
```