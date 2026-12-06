```python
import sys
import re

def main():
    data = sys.stdin.buffer.read().decode('latin-1')
    def bad():
        print("malformed input")
        sys.exit(2)
    if not data.endswith("\n"):
        bad()
    lines = data.split("\n")[:-1]
    dim = re.compile(r'[0-9]+')
    ent = re.compile(r'-?[0-9]+')

    def toks(line):
        return [t for t in line.split(' ') if t != ""]

    pos = 0
    def header():
        nonlocal pos
        if pos >= len(lines):
            bad()
        t = toks(lines[pos])
        pos += 1
        if len(t) != 2:
            bad()
        for x in t:
            if not dim.fullmatch(x) or int(x) < 1:
                bad()
        return int(t[0]), int(t[1])

    def matrix(rows, cols):
        nonlocal pos
        if pos + rows > len(lines):
            bad()
        m = []
        for _ in range(rows):
            t = toks(lines[pos])
            pos += 1
            if len(t) != cols:
                bad()
            for x in t:
                if not ent.fullmatch(x):
                    bad()
            m.append([int(x) for x in t])
        return m

    r, c = header()
    A = matrix(r, c)
    p, q = header()
    B = matrix(p, q)
    if pos != len(lines):
        bad()
    if c != p:
        print("dimension mismatch")
        sys.exit(1)
    Bt = list(zip(*B))
    out = []
    for row in A:
        out.append(" ".join(str(sum(a * b for a, b in zip(row, col))) for col in Bt))
    sys.stdout.write("\n".join(out) + "\n")
    sys.exit(0)

main()
```