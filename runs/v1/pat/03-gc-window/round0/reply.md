```pat
"""Sliding-window GC content."""

def pad4(n: int) -> str:
    """Zero-pad a number to four digits.

    n: the number.
    returns: its decimal text, at least four digits.
    """
    var s = f"{n}"
    while len(s) < 4:
        s = "0" + s
    return s

def main():
    """Read the input and print the GC fraction of each window."""
    var text = read_file("/dev/stdin").unwrap()
    var lines = text.split("\n")
    var head = lines[0].trim().split(" ")
    w = head[0].parse_int().unwrap()
    s = head[1].parse_int().unwrap()
    var pre: list[int] = [0]
    var total = 0
    for i in range(1, len(lines)):
        line = lines[i]
        for c in line:
            if c == 'G' or c == 'C' or c == 'g' or c == 'c':
                total += 1
            pre.append(total)
    n = len(pre) - 1
    var p = 0
    while p + w <= n:
        g = pre[p + w] - pre[p]
        v = round(float(g) * 10000.0 / float(w))
        print(f"{p + 1}\t{p + w}\t{v / 10000}.{pad4(v % 10000)}")
        p += s
```