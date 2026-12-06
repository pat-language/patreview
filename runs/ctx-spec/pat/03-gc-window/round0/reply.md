```pat
"""Sliding-window GC content."""

def main():
    """Read the sequence from stdin and print each window's GC fraction."""
    var text = read_file("/dev/stdin").unwrap()
    var lines = text.split("\n")
    var head = lines[0].trim().split(" ")
    var w = head[0].parse_int().unwrap()
    var step = head[1].parse_int().unwrap()
    var parts = lines[1:]
    var seq = "".join(parts)
    var n = seq.byte_len()
    var pre: list[int] = [0]
    var acc = 0
    for i in range(n):
        var b = int(seq.byte(i))
        if b == 71 or b == 67 or b == 103 or b == 99:
            acc += 1
        pre.append(acc)
    var p = 0
    while p + w <= n:
        var c = pre[p + w] - pre[p]
        var g = float(c) / float(w)
        print(f"{p + 1}\t{p + w}\t{g:.4f}")
        p += step
```