```python
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.setrecursionlimit(10000)

NAMECH = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_")


class Bad(Exception):
    pass


def process(s):
    n = len(s)
    pos = 0
    total = Decimal(0)
    counts = [0, 0]  # leaves, internal

    def digits():
        nonlocal pos
        st = pos
        while pos < n and s[pos] in "0123456789":
            pos += 1
        if pos == st:
            raise Bad
        return s[st:pos]

    def name_length():
        nonlocal pos, total
        while pos < n and s[pos] in NAMECH:
            pos += 1
        if pos < n and s[pos] == ':':
            pos += 1
            t = digits()
            if pos < n and s[pos] == '.':
                pos += 1
                t += '.' + digits()
            total += Decimal(t)

    def subtree():
        nonlocal pos
        if pos < n and s[pos] == '(':
            pos += 1
            counts[1] += 1
            d = subtree()
            while pos < n and s[pos] == ',':
                pos += 1
                d = max(d, subtree())
            if pos >= n or s[pos] != ')':
                raise Bad
            pos += 1
            name_length()
            return d + 1
        else:
            name_length()
            counts[0] += 1
            return 0

    d = subtree()
    if pos >= n or s[pos] != ';' or pos != n - 1:
        raise Bad
    x = total.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
    return "leaves=%d internal=%d depth=%d length=%s" % (counts[0], counts[1], d, format(x, 'f'))


def main():
    data = sys.stdin.read()
    out = []
    for line in data.split('\n'):
        if line == '':
            continue
        try:
            out.append(process(line))
        except Bad:
            out.append("error")
    sys.stdout.write(''.join(o + '\n' for o in out))


main()
```