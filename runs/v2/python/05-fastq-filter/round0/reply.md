```python
import sys

def main():
    data = sys.stdin.buffer.read().decode("latin-1")
    lines = data.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    first = lines[0].split()
    minlen = int(first[0])
    minq = int(first[1])
    rest = lines[1:]
    out = []
    n = len(rest)
    r = 0
    allowed = set("ACGTN")
    while r * 4 < n:
        chunk = rest[r * 4:r * 4 + 4]
        rec = r + 1
        ok = len(chunk) == 4
        if ok:
            h, s, p, q = chunk
            if not h.startswith("@") or not p.startswith("+"):
                ok = False
            elif any(c not in allowed for c in s):
                ok = False
            elif len(q) != len(s):
                ok = False
            elif any(not (33 <= ord(c) <= 126) for c in q):
                ok = False
        if not ok:
            sys.stdout.write("".join(out))
            sys.stdout.flush()
            sys.stderr.write("error: malformed record %d\n" % rec)
            sys.stderr.flush()
            sys.exit(2)
        L = len(s)
        if L >= minlen:
            total = sum(ord(c) - 33 for c in q)
            if total >= minq * L:
                out.append(h + "\n" + s + "\n+\n" + q + "\n")
        r += 1
    sys.stdout.write("".join(out))
    sys.stdout.flush()

main()
```