Notes on parsing: split on `\n` only, so a stray `\r` is not stripped and makes the line invalid or part of a field. Digits must be ASCII (`isdigit` on ASCII-only input is fine, but I check explicitly). Sorting is by chromosome in ASCII order, then by start and end.

```python
import sys

def main():
    data = sys.stdin.buffer.read().decode('ascii', errors='replace')
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    by = {}
    invalid = 0
    for i, line in enumerate(lines, 1):
        if line == '' or line[0] == '#':
            continue
        f = line.split('\t')
        ok = False
        if len(f) == 3:
            c, s, e = f
            if c and ' ' not in c and s and e \
               and all('0' <= ch <= '9' for ch in s) \
               and all('0' <= ch <= '9' for ch in e):
                s = int(s)
                e = int(e)
                if s <= e:
                    ok = True
                    by.setdefault(c, []).append((s, e))
        if not ok:
            invalid += 1
            sys.stderr.write("line %d: invalid\n" % i)
    out = []
    for c in sorted(by):
        iv = sorted(by[c])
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
    sys.stdout.write(''.join(out))

main()
```