```pat
"""Sliding-window GC content of a DNA sequence read from stdin."""

def main() throws IoError:
    """Read W S and the sequence, print the GC fraction of each window.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    header = [t for t in lines[0].trim().split(" ") if t != ""]
    w = header[0].parse_int().unwrap()
    s = header[1].parse_int().unwrap()
    var pre = [0]
    var total = 0
    for i in range(1, len(lines)):
        for c in lines[i]:
            if c == 'G' or c == 'C' or c == 'g' or c == 'c':
                total += 1
            pre.append(total)
    n = len(pre) - 1
    var p = 0
    while p + w <= n:
        gc = pre[p + w] - pre[p]
        frac = float(gc) / float(w)
        print(f"{p + 1}\t{p + w}\t{frac:.4f}")
        p += s
```