```python
import sys, re

KEY = re.compile(r'[A-Za-z0-9_]+')
VAL = re.compile(r'-?[0-9]{1,7}')


def fmt(p, q):
    # exact rounding of p/q (q > 0) to 4 decimals
    neg = p < 0
    v = abs(p) * 10000
    r = (2 * v + q) // (2 * q)
    s = "%d.%04d" % (r // 10000, r % 10000)
    if neg and r > 0:
        s = "-" + s
    return s


stats = {}


def line_for(k):
    n, s, qq = stats.get(k, (0, 0, 0))
    if n == 0:
        return "%s\t0\tNA\tNA" % k
    m = fmt(s, n)
    if n == 1:
        return "%s\t1\t%s\tNA" % (k, m)
    v = fmt(n * qq - s * s, n * (n - 1))
    return "%s\t%d\t%s\t%s" % (k, n, m, v)


def main():
    data = sys.stdin.read().split('\n')
    out = []
    bad = 0
    for line in data:
        t = [x for x in line.split(' ') if x]
        if not t:
            continue
        if len(t) == 2:
            if t[0] == '?' and KEY.fullmatch(t[1]):
                out.append(line_for(t[1]))
                continue
            if KEY.fullmatch(t[0]) and VAL.fullmatch(t[1]):
                x = int(t[1])
                n, s, qq = stats.get(t[0], (0, 0, 0))
                stats[t[0]] = (n + 1, s + x, qq + x * x)
                continue
        bad += 1
        sys.stderr.write("malformed line: %r\n" % line)
    out.append("== final")
    for k in sorted(stats):
        out.append(line_for(k))
    out.append("malformed %d" % bad)
    sys.stdout.write("\n".join(out) + "\n")


main()
```