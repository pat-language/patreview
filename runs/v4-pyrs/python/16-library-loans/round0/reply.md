```python
import sys, re

def main():
    data = sys.stdin.read().split('\n')
    out = []
    bad = False
    cur = 0
    members = {}   # name -> [limit, balance]
    loans = {}     # member -> {book: [due, ren]}
    books = {}     # book -> dict(total, shelf, queue, aside)
    aside = {}     # (book, member) -> until

    def money(c):
        return "%d.%02d" % (c // 100, c % 100)

    def free(book, s):
        b = books[book]
        if not b['queue']:
            b['shelf'] += 1
        else:
            m = b['queue'].pop(0)
            aside[(book, m)] = s + 3
            out.append("hold %s for %s until %d" % (book, m, s + 3))

    dre = re.compile(r'^[0-9]{1,9}$')
    mre = re.compile(r'^[a-z]+$')
    bre = re.compile(r'^[A-Z0-9-]+$')
    are = re.compile(r'^[0-9]{1,7}\.[0-9]{2}$')

    def valid(t):
        if not t:
            return False
        c = t[0]
        n = len(t)
        if c == 'addbook':
            return n == 4 and dre.match(t[1]) and bre.match(t[2]) and dre.match(t[3]) and int(t[3]) >= 1
        if c == 'join':
            if n == 3:
                return dre.match(t[1]) and mre.match(t[2])
            return n == 4 and dre.match(t[1]) and mre.match(t[2]) and dre.match(t[3]) and int(t[3]) >= 1
        if c in ('borrow', 'return', 'reserve', 'renew'):
            return n == 4 and dre.match(t[1]) and mre.match(t[2]) and bre.match(t[3])
        if c == 'pay':
            if n == 4 and dre.match(t[1]) and mre.match(t[2]) and are.match(t[3]):
                return int(t[3].replace('.', '')) > 0
            return False
        if c == 'report':
            return n == 2 and dre.match(t[1])
        return False

    for ln, line in enumerate(data, 1):
        t = line.split()
        if not t:
            continue
        def refuse(msg):
            nonlocal bad
            bad = True
            out.append("line %d: %s" % (ln, msg))
        if not valid(t):
            refuse("bad command")
            continue
        day = int(t[1])
        if day < cur:
            refuse("day out of order")
            continue
        cur = day
        while aside:
            k = min(aside, key=lambda k: (aside[k], k[0], k[1]))
            u = aside[k]
            if not u < day:
                break
            del aside[k]
            out.append("expired %s for %s" % (k[0], k[1]))
            free(k[0], u + 1)
        c = t[0]
        if c == 'addbook':
            bk = t[2]
            n = int(t[3])
            if bk not in books:
                books[bk] = {'total': 0, 'shelf': 0, 'queue': []}
            books[bk]['total'] += n
            out.append("added %s copies %d" % (bk, books[bk]['total']))
            for _ in range(n):
                free(bk, day)
        elif c == 'join':
            m = t[2]
            if m in members:
                refuse("member exists " + m)
                continue
            lim = int(t[3]) if len(t) == 4 else 3
            members[m] = [lim, 0]
            loans[m] = {}
            out.append("joined %s limit %d" % (m, lim))
        elif c == 'report':
            out.append("report day %d" % day)
            for m in sorted(members):
                out.append("member %s owes %s loans %d" % (m, money(members[m][1]), len(loans[m])))
                for bk in sorted(loans[m]):
                    d, r = loans[m][bk]
                    out.append("loan %s %s due %d renewals %d" % (m, bk, d, r))
            for bk in sorted(books):
                b = books[bk]
                L = sum(1 for m in loans if bk in loans[m])
                A = sum(1 for k in aside if k[0] == bk)
                out.append("book %s total %d shelf %d loaned %d aside %d queue %d" %
                           (bk, b['total'], b['shelf'], L, A, len(b['queue'])))
        elif c == 'pay':
            m = t[2]
            if m not in members:
                refuse("unknown member " + m)
                continue
            a = int(t[3].replace('.', ''))
            if a > members[m][1]:
                refuse("exceeds balance " + money(members[m][1]))
                continue
            members[m][1] -= a
            out.append("paid %s %s balance %s" % (m, money(a), money(members[m][1])))
        else:
            m, bk = t[2], t[3]
            if m not in members:
                refuse("unknown member " + m)
                continue
            if bk not in books:
                refuse("unknown book " + bk)
                continue
            mem = members[m]
            ml = loans[m]
            b = books[bk]
            blocked = mem[1] >= 300
            if c == 'borrow':
                if bk in ml:
                    refuse("already borrowed"); continue
                if blocked:
                    refuse("fees owed " + money(mem[1])); continue
                if any(v[0] < day for v in ml.values()):
                    refuse("overdue loan"); continue
                if len(ml) >= mem[0]:
                    refuse("limit reached"); continue
                if (bk, m) in aside:
                    del aside[(bk, m)]
                elif b['shelf'] > 0:
                    b['shelf'] -= 1
                else:
                    refuse("unavailable"); continue
                ml[bk] = [day + 14, 0]
                out.append("borrowed %s %s due %d" % (m, bk, day + 14))
            elif c == 'return':
                if bk not in ml:
                    refuse("not borrowed"); continue
                due = ml[bk][0]
                del ml[bk]
                fee = min(500, 25 * max(0, day - due))
                mem[1] += fee
                s = "returned %s %s" % (m, bk)
                if fee:
                    s += " fee " + money(fee)
                out.append(s)
                free(bk, day)
            elif c == 'renew':
                if bk not in ml:
                    refuse("not borrowed"); continue
                if blocked:
                    refuse("fees owed " + money(mem[1])); continue
                ln_ = ml[bk]
                if day > ln_[0]:
                    refuse("overdue loan"); continue
                if ln_[1] >= 2:
                    refuse("renewal limit"); continue
                if b['queue']:
                    refuse("holds pending"); continue
                ln_[0] = day + 14
                ln_[1] += 1
                out.append("renewed %s %s due %d" % (m, bk, day + 14))
            elif c == 'reserve':
                if blocked:
                    refuse("fees owed " + money(mem[1])); continue
                if bk in ml:
                    refuse("already borrowed"); continue
                if m in b['queue'] or (bk, m) in aside:
                    refuse("already reserved"); continue
                if b['shelf'] > 0:
                    refuse("available"); continue
                b['queue'].append(m)
                out.append("reserved %s %s position %d" % (m, bk, len(b['queue'])))
    sys.stdout.write(''.join(x + '\n' for x in out))
    sys.exit(1 if bad else 0)

main()
```