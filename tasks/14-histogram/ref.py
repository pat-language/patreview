import re
import sys
from collections import Counter

INT = re.compile(r"-?[0-9]{1,12}")


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    b = int(lines[0])
    bins = Counter()
    invalid = 0
    for no, line in enumerate(lines[1:], 2):
        if INT.fullmatch(line):
            bins[int(line) // b] += 1
        else:
            invalid += 1
            print(f"line {no}: not an integer: {line!r}", file=sys.stderr)
    out = []
    if bins:
        mx = max(bins.values())
        for k in range(min(bins), max(bins) + 1):
            c = bins[k]
            out.append(f"{k * b}\t{k * b + b - 1}\t{c}\t{'#' * (c * 40 // mx)}\n")
    out.append(f"invalid {invalid}\n")
    sys.stdout.write("".join(out))


main()
