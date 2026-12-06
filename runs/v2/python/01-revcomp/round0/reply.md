```python
import sys

def main():
    data = sys.stdin.read().split("\n")
    table = str.maketrans("ACGTNacgtn", "TGCANtgcan")
    out = []
    header = None
    seq = []

    def flush():
        if header is None:
            return
        out.append(header)
        s = "".join(seq).translate(table)[::-1]
        for i in range(0, len(s), 60):
            out.append(s[i:i + 60])

    for line in data:
        if line == "":
            continue
        if line.startswith(">"):
            flush()
            header = line
            seq = []
        else:
            seq.append(line)
    flush()
    if out:
        sys.stdout.write("\n".join(out) + "\n")

main()
```