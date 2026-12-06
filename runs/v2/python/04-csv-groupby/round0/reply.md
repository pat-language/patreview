```python
import sys
import re
from fractions import Fraction

def fmt(fr):
    n = round(fr * 100)
    sign = "-" if n < 0 else ""
    n = abs(n)
    return "%s%d.%02d" % (sign, n // 100, n % 100)

def main():
    data = sys.stdin.read()
    lines = data.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    key_re = re.compile(r"[A-Za-z0-9_]+")
    val_re = re.compile(r"-?[0-9]{1,9}")
    groups = {}
    skipped = 0
    for line in lines[1:]:
        if line == "":
            continue
        if line.count(",") == 1:
            k, v = line.split(",")
            if key_re.fullmatch(k) and val_re.fullmatch(v):
                groups.setdefault(k, []).append(int(v))
                continue
        skipped += 1
        sys.stderr.write("malformed line: %r\n" % line)
    out = []
    for k in sorted(groups):
        vals = sorted(groups[k])
        c = len(vals)
        mean = Fraction(sum(vals), c)
        if c % 2:
            med = Fraction(vals[c // 2])
        else:
            med = Fraction(vals[c // 2 - 1] + vals[c // 2], 2)
        out.append("%s\t%d\t%s\t%s\n" % (k, c, fmt(mean), fmt(med)))
    out.append("skipped %d\n" % skipped)
    sys.stdout.write("".join(out))

main()
```