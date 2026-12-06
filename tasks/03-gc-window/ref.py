import sys


def main():
    lines = sys.stdin.read().split("\n")
    w, s = map(int, lines[0].split())
    seq = "".join(lines[1:])
    pre = [0]
    acc = 0
    for ch in seq:
        if ch in "GCgc":
            acc += 1
        pre.append(acc)
    out = []
    p = 0
    while p + w <= len(seq):
        g = pre[p + w] - pre[p]
        out.append(f"{p + 1}\t{p + w}\t{g / w:.4f}\n")
        p += s
    sys.stdout.write("".join(out))


main()
