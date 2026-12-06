```pat
"""Sliding-window GC content of one DNA sequence."""

def main():
    """Read W, S and the sequence from stdin, print the GC fraction of each window."""
    text = read_file("/dev/stdin").unwrap()
    lines = text.split("\n")
    head = lines[0].split(" ")
    w = head[0].parse_int().unwrap()
    s = head[1].parse_int().unwrap()
    var pre: list[int] = [0]
    var acc = 0
    for i in range(1, len(lines)):
        line = lines[i]
        for j in range(line.byte_len()):
            b = int(line.byte(j))
            if b == 71 or b == 67 or b == 103 or b == 99:
                acc += 1
            pre.append(acc)
    total = len(pre) - 1
    var p = 0
    while p + w <= total:
        gc = pre[p + w] - pre[p]
        v = (gc * 20000 + w) / (2 * w)
        ip = v / 10000
        var fs = str(v % 10000)
        while len(fs) < 4:
            fs = "0" + fs
        print(f"{p + 1}\t{p + w}\t{ip}.{fs}")
        p += s
```