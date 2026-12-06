```python
import sys, re

def main():
    data = sys.stdin.buffer.read().decode('latin-1')
    if data.endswith("\n"):
        data = data[:-1]
    lines = data.split("\n")
    dig = re.compile(r'[0-9]+')
    ent = re.compile(r'-?[0-9]+')

    def bad():
        print("malformed input")
        sys.exit(2)

    def dims(i):
        if i >= len(lines):
            bad()
        t = [x for x in lines[i].split(" ") if x != ""]
        if len(t) != 2 or not all(dig.fullmatch(x) for x in t):
            bad()
        a, b = int(t[0]), int(t[1])
        if a < 1 or b < 1:
            bad()
        return a, b

    def rows(start, n, m):
        res = []
        for i in range(start, start + n):
            t = [x for x in lines[i].split(" ") if x != ""]
            if len(t) != m or not all(ent.fullmatch(x) for x in t):
                bad()
            res.append([int(x) for x in t])
        return res

    r, c = dims(0)
    if 1 + r >= len(lines):
        bad()
    p, q = dims(1 + r)
    if len(lines) != 2 + r + p:
        bad()
    A = rows(1, r, c)
    B = rows(2 + r, p, q)
    if c != p:
        print("dimension mismatch")
        sys.exit(1)
    Bt = list(zip(*B))
    out = []
    for row in A:
        out.append(" ".join(str(sum(x * y for x, y in zip(row, col))) for col in Bt))
    sys.stdout.write("\n".join(out) + "\n")
    sys.exit(0)

main()
```