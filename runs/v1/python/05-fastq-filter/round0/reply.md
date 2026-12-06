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
    out = sys.stdout
    nrec = (len(rest) + 3) // 4
    kept = 0
    valid_seq = set("ACGTN")
    for r in range(1, nrec + 1):
        rec = rest[(r - 1) * 4:(r - 1) * 4 + 4]
        ok = False
        if len(rec) == 4:
            h, s, p, q = rec
            if (h.startswith("@") and p.startswith("+")
                    and len(s) == len(q)
                    and all(c in valid_seq for c in s)
                    and all(33 <= ord(c) <= 126 for c in q)):
                ok = True
        if not ok:
            out.flush()
            sys.stderr.write("error: malformed record %d\n" % r)
            sys.exit(2)
        L = len(s)
        if L >= minlen and sum(ord(c) - 33 for c in q) >= minq * L:
            out.write(h + "\n" + s + "\n+\n" + q + "\n")
            kept += 1
    out.flush()
    sys.stderr.write("kept %d of %d records\n" % (kept, nrec))

main()
```