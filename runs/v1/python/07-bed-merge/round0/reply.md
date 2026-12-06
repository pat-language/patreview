```python
import sys

def main():
    data = sys.stdin.buffer.read().decode("ascii", "replace")
    lines = data.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    chroms = {}
    invalid = 0
    for i, line in enumerate(lines, 1):
        if line == "" or line[0] == "#":
            continue
        f = line.split("\t")
        ok = False
        if len(f) == 3:
            c, s, e = f
            if (c and " " not in c and s.isascii() and e.isascii()
                    and s.isdigit() and e.isdigit() and int(s) <= int(e)):
                ok = True
        if ok:
            chroms.setdefault(c, []).append((int(s), int(e)))
        else:
            invalid += 1
            sys.stderr.write("line %d: invalid\n" % i)
    out = []
    for c in sorted(chroms):
        iv = sorted(chroms[c])
        cs, ce, n = iv[0][0], iv[0][1], 1
        for s, e in iv[1:]:
            if s <= ce:
                if e > ce:
                    ce = e
                n += 1
            else:
                out.append("%s\t%d\t%d\t%d\n" % (c, cs, ce, n))
                cs, ce, n = s, e, 1
        out.append("%s\t%d\t%d\t%d\n" % (c, cs, ce, n))
    out.append("invalid %d\n" % invalid)
    sys.stdout.write("".join(out))

main()
```