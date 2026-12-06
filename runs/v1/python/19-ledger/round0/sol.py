import sys, re

ACC = re.compile(r'[A-Za-z0-9_]+')
AMT = re.compile(r'([0-9]+)\.([0-9]{2})')

def parse_amt(s):
    m = AMT.fullmatch(s)
    if not m:
        return None
    v = int(m.group(1)) * 100 + int(m.group(2))
    return v if v > 0 else None

def fmt(c):
    return "%d.%02d" % (c // 100, c % 100)

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    out = []
    bal = {}
    for n, line in enumerate(lines, 1):
        t = [x for x in line.split(' ') if x != '']
        if not t:
            continue
        cmd = t[0]
        args = t[1:]
        ok = False
        amt = None
        if cmd in ('open', 'balance') and len(args) == 1:
            ok = ACC.fullmatch(args[0]) is not None
        elif cmd in ('deposit', 'withdraw') and len(args) == 2:
            amt = parse_amt(args[1])
            ok = ACC.fullmatch(args[0]) is not None and amt is not None
        elif cmd == 'transfer' and len(args) == 3:
            amt = parse_amt(args[2])
            ok = (ACC.fullmatch(args[0]) is not None and
                  ACC.fullmatch(args[1]) is not None and amt is not None)
        if not ok:
            out.append("line %d: bad command" % n)
            continue
        if cmd == 'open':
            if args[0] in bal:
                out.append("line %d: account exists %s" % (n, args[0]))
            else:
                bal[args[0]] = 0
            continue
        named = args[:2] if cmd == 'transfer' else args[:1]
        missing = None
        for a in named:
            if a not in bal:
                missing = a
                break
        if missing is not None:
            out.append("line %d: unknown account %s" % (n, missing))
            continue
        if cmd == 'balance':
            out.append("%s %s" % (args[0], fmt(bal[args[0]])))
        elif cmd == 'deposit':
            bal[args[0]] += amt
        elif cmd == 'withdraw':
            if bal[args[0]] < amt:
                out.append("line %d: insufficient funds" % n)
            else:
                bal[args[0]] -= amt
        else:
            f, to = args[0], args[1]
            if f == to:
                out.append("line %d: same account" % n)
            elif bal[f] < amt:
                out.append("line %d: insufficient funds" % n)
            else:
                bal[f] -= amt
                bal[to] += amt
    out.append("---")
    for a in sorted(bal):
        out.append("%s %s" % (a, fmt(bal[a])))
    sys.stdout.write("\n".join(out) + "\n")

main()
