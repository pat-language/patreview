```python
import sys
import re


def main():
    data = sys.stdin.buffer.read().decode("ascii", errors="replace")
    lines = data.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    B = int(lines[0].strip())
    pat = re.compile(r"-?[0-9]{1,12}")
    counts = {}
    invalid = 0
    for i, line in enumerate(lines[1:], start=2):
        if pat.fullmatch(line):
            k = int(line) // B
            counts[k] = counts.get(k, 0) + 1
        else:
            invalid += 1
            sys.stderr.write("invalid line %d\n" % i)
    out = []
    if counts:
        lo_k = min(counts)
        hi_k = max(counts)
        mx = max(counts.values())
        for k in range(lo_k, hi_k + 1):
            c = counts.get(k, 0)
            bar = "#" * (c * 40 // mx)
            out.append("%d\t%d\t%d\t%s" % (k * B, k * B + B - 1, c, bar))
    out.append("invalid %d" % invalid)
    sys.stdout.write("\n".join(out) + "\n")


main()
```