import sys
from collections import Counter

TR = str.maketrans("ACGT", "TGCA")


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    k, n = map(int, lines[0].split())
    cnt = Counter()
    for line in lines[1:]:
        for seg in line.split("N"):
            L = len(seg)
            if L < k:
                continue
            rc = seg.translate(TR)[::-1]
            for i in range(L - k + 1):
                f = seg[i:i + k]
                r = rc[L - i - k:L - i]
                cnt[f if f <= r else r] += 1
    top = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[:n]
    sys.stdout.write("".join(f"{km}\t{c}\n" for km, c in top))


main()
