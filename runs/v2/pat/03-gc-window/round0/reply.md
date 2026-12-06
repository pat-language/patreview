```pat
"""Sliding-window GC content."""

def main():
    """Read W S and a sequence from stdin, print the GC fraction of each window."""
    text = read_file("/dev/stdin").unwrap_or("")
    lines = text.split("\n")
    parts = lines[0].trim().split(" ")
    w = parts[0].parse_int().unwrap()
    step = parts[1].parse_int().unwrap()
    var pre: list[int] = [0]
    var total = 0
    for k in range(1, len(lines)):
        line = lines[k]
        for i in range(line.byte_len()):
            b = int(line.byte(i))
            if b == 71 or b == 67 or b == 103 or b == 99:
                total += 1
            pre.append(total)
    n = len(pre) - 1
    var p = 0
    while p + w <= n:
        cnt = pre[p + w] - pre[p]
        v = (cnt * 20000 + w) / (2 * w)
        whole = v / 10000
        var fs = str(v % 10000)
        while len(fs) < 4:
            fs = "0" + fs
        print(f"{p + 1}\t{p + w}\t{whole}.{fs}")
        p += step
```