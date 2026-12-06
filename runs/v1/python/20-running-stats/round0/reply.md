```python
import sys, re
from fractions import Fraction

KEY = re.compile(r'[A-Za-z0-9_]+')
VAL = re.compile(r'-?[0-9]{1,7}')

def fmt(f):
    r = round(f * 10000)
    s = '-' if r < 0 else ''
    q, m = divmod(abs(r), 10000)
    return "%s%d.%04d" % (s, q, m)

def line_for(key, st):
    n, s, ss = st
    if n == 0:
        return "%s\t0\tNA\tNA" % key
    mean = fmt(Fraction(s, n))
    if n == 1:
        return "%s\t1\t%s\tNA" % (key, mean)
    var = fmt(Fraction(n * ss - s * s, n * (n - 1)))
    return "%s\t%d\t%s\t%s" % (key, n, mean, var)

def main():
    data = sys.stdin.read().split('\n')
    stats = {}
    out = []
    bad = 0
    for line in data:
        t = [x for x in line.split(' ') if x]
        if not t:
            continue
        if len(t) == 2:
            if t[0] == '?' and KEY.fullmatch(t[1]):
                k = t[1]
                out.append(line_for(k, stats.get(k, (0, 0, 0))))
                continue
            if KEY.fullmatch(t[0]) and VAL.fullmatch(t[1]):
                v = int(t[1])
                n, s, ss = stats.get(t[0], (0, 0, 0))
                stats[t[0]] = (n + 1, s + v, ss + v * v)
                continue
        bad += 1
        sys.stderr.write("malformed line: %r\n" % line)
    out.append("== final")
    for k in sorted(stats):
        out.append(line_for(k, stats[k]))
    out.append("malformed %d" % bad)
    sys.stdout.write("\n".join(out) + "\n")

main()
```