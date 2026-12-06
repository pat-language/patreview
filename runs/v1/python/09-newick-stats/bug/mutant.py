import sys, re
from decimal import Decimal

sys.setrecursionlimit(10000)
NAME = re.compile(r'[A-Za-z0-9_]*')
LEN = re.compile(r':([0-9]+(?:\.[0-9]+)?)')


def process(s):
    pos = 0
    leaves = 0
    internal = 0
    total = Decimal(0)

    def sub():
        nonlocal pos, leaves, internal, total
        if s[pos:pos + 1] == '(':
            pos += 1
            internal += 1
            md = 0
            while True:
                d = sub()
                md = max(md, d)
                c = s[pos:pos + 1]
                if c == ',':
                    pos += 1
                elif c == ')':
                    pos += 1
                    break
                else:
                    raise ValueError
            depth = md + 1
        else:
            leaves += 1
            depth = 0
        pos = NAME.match(s, pos).end()
        m = LEN.match(s, pos)
        if m and m.group(1) != '0':
            total += Decimal(m.group(1))
            pos = m.end()
        return depth

    try:
        d = sub()
        if s[pos:pos + 1] != ';' or pos + 1 != len(s):
            return "error"
    except ValueError:
        return "error"
    return "leaves=%d internal=%d depth=%d length=%s" % (leaves, internal, d, format(total, '.4f'))


def main():
    out = []
    for line in sys.stdin.read().split('\n'):
        if line == '':
            continue
        out.append(process(line))
    if out:
        sys.stdout.write('\n'.join(out) + '\n')


main()
