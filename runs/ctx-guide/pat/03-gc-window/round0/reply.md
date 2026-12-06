```pat
"""Sliding-window GC content of a DNA sequence read from stdin."""

def main() throws IoError:
    """Read the window parameters and sequence, print GC fraction per window.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) == 0:
        return
    head = [w for w in lines[0].trim().split(" ") if w != ""]
    w = head[0].parse_int().unwrap()
    s = head[1].parse_int().unwrap()
    var pre: list[int] = [0]
    for i in range(1, len(lines)):
        for c in lines[i].trim():
            var add = 0
            if c == 'G' or c == 'C' or c == 'g' or c == 'c':
                add = 1
            pre.append(pre[len(pre) - 1] + add)
    total = len(pre) - 1
    tab = "\t"
    var p = 0
    while p + w <= total:
        cnt = pre[p + w] - pre[p]
        g = float(cnt) / float(w)
        a = p + 1
        b = p + w
        print(f"{a}{tab}{b}{tab}{g:.4f}")
        p += s
```