```python
import sys

def main():
    data = sys.stdin.read().split("\n")
    table = str.maketrans("ACGTNacgtn", "TGCANtgcan")
    out = []
    header = None
    parts = []

    def flush():
        if header is None:
            return
        out.append(header)
        seq = "".join(parts).translate(table)[::-1]
        for i in range(0, len(seq), 60):
            out.append(seq[i:i + 60])

    for line in data:
        if line.startswith(">"):
            flush()
            header = line
            parts = []
        elif line.strip() == "":
            continue
        else:
            parts.append(line.strip())
    flush()
    if out:
        sys.stdout.write("\n".join(out) + "\n")

main()
```