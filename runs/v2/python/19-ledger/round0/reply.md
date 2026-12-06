Key details: tokens split on spaces only (not other whitespace); validate account names with a strict ASCII regex and amounts as `\d+\.\d\d` with value > 0. I read stdin as bytes and decode as ASCII to be safe.

Order of checks: the syntax is validated first (including all names and amounts), then existence, then same-account, then funds.

```python
import sys, re

def main():
    data = sys.stdin.buffer.read().decode('ascii', 'replace')
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    acc_re = re.compile(r'[A-Za-z0-9_]+\Z')
    amt_re = re.compile(r'[0-9]+\.[0-9]{2}\Z')
    bal = {}
    out = []

    def fmt(c):
        return "%d.%02d" % (c // 100, c % 100)

    def valid_acc(s):
        return acc_re.match(s) is not None

    def parse_amt(s):
        if not amt_re.match(s):
            return None
        i, f = s.split('.')
        v = int(i) * 100 + int(f)
        return v if v > 0 else None

    for n, line in enumerate(lines, 1):
        t = [x for x in line.split(' ') if x != '']
        if not t:
            continue
        cmd = t[0]
        arity = {'open': 2, 'deposit': 3, 'withdraw': 3, 'transfer': 4, 'balance': 2}
        if cmd not in arity or len(t) != arity[cmd]:
            out.append("line %d: bad command" % n)
            continue
        accs = []
        amt = None
        if cmd in ('open', 'balance'):
            accs = [t[1]]
        elif cmd in ('deposit', 'withdraw'):
            accs = [t[1]]
            amt = parse_amt(t[2])
            if amt is None:
                out.append("line %d: bad command" % n)
                continue
        else:
            accs = [t[1], t[2]]
            amt = parse_amt(t[3])
            if amt is None:
                out.append("line %d: bad command" % n)
                continue
        if not all(valid_acc(a) for a in accs):
            out.append("line %d: bad command" % n)
            continue
        if cmd == 'open':
            if accs[0] in bal:
                out.append("line %d: account exists %s" % (n, accs[0]))
            else:
                bal[accs[0]] = 0
            continue
        missing = None
        for a in accs:
            if a not in bal:
                missing = a
                break
        if missing is not None:
            out.append("line %d: unknown account %s" % (n, missing))
            continue
        if cmd == 'balance':
            out.append("%s %s" % (accs[0], fmt(bal[accs[0]])))
        elif cmd == 'deposit':
            bal[accs[0]] += amt
        elif cmd == 'withdraw':
            if bal[accs[0]] < amt:
                out.append("line %d: insufficient funds" % n)
            else:
                bal[accs[0]] -= amt
        else:
            if accs[0] == accs[1]:
                out.append("line %d: same account" % n)
            elif bal[accs[0]] < amt:
                out.append("line %d: insufficient funds" % n)
            else:
                bal[accs[0]] -= amt
                bal[accs[1]] += amt
    out.append("---")
    for a in sorted(bal):
        out.append("%s %s" % (a, fmt(bal[a])))
    sys.stdout.write("\n".join(out) + "\n")

main()
```