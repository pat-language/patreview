```python
import sys, re
from fractions import Fraction

def fmt(x):
    n = round(x * 100)
    s = "-" if n < 0 else ""
    n = abs(n)
    return f"{s}{n // 100}.{n % 100:02d}"

def main():
    data = sys.stdin.read()
    lines = data.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    pat = re.compile(r"([A-Za-z0-9_]+),(-?[0-9]{1,9})")
    groups = {}
    skipped = 0
    for line in lines[1:]:
        if line == "":
            continue
        m = pat.fullmatch(line)
        if not m:
            skipped += 1
            sys.stderr.write("malformed line: %r\n" % line)
            continue
        groups.setdefault(m.group(1), []).append(int(m.group(2)))
    out = []
    for k in sorted(groups):
        v = sorted(groups[k])
        c = len(v)
        mean = Fraction(sum(v), c)
        if c % 2:
            med = Fraction(v[c // 2])
        else:
            med = Fraction(v[c // 2 - 1] + v[c // 2], 2)
        out.append(f"{k}\t{c}\t{fmt(mean)}\t{fmt(med)}")
    out.append(f"skipped {skipped}")
    sys.stdout.write("\n".join(out) + "\n")

main()
```