import sys

def main():
    data = sys.stdin.read().split("\n")
    w, s = data[0].split()
    w = int(w)
    s = int(s)
    seq = "".join(line.strip() for line in data[1:])
    L = len(seq)
    pre = [0] * (L + 1)
    c = 0
    for i, ch in enumerate(seq):
        if ch in "GCgc":
            c += 1
        pre[i + 1] = c
    out = []
    p = 0
    while p + w <= L:
        gc = (pre[p + w] - pre[p]) / w
        out.append("%d\t%d\t%.4f\n" % (p + 1, p + w, gc))
        p += s
    sys.stdout.write("".join(out))

main()
