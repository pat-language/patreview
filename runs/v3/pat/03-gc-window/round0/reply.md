```pat
"""Sliding-window GC content."""

def main():
    """Read the sequence from stdin and print the GC fraction of each window."""
    var f = open("/dev/stdin", "r").unwrap()
    var text = f.read().unwrap()
    var lines = text.split("\n")
    var head = lines[0].trim().split(" ")
    var w = head[0].parse_int().unwrap()
    var s = head[1].parse_int().unwrap()
    var pre: list[int] = [0]
    var acc = 0
    for k in range(1, len(lines)):
        var line = lines[k]
        for i in range(line.byte_len()):
            var b = int(line.byte(i))
            if b == 71 or b == 67 or b == 103 or b == 99:
                acc += 1
            pre.append(acc)
    var total = len(pre) - 1
    var p = 0
    while p + w <= total:
        var cnt = pre[p + w] - pre[p]
        var gc = float(cnt) / float(w)
        print(f"{p + 1}\t{p + w}\t{gc:.4f}")
        p += s
```