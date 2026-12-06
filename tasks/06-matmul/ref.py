import re
import sys

DIM = re.compile(r"[0-9]+")
ENT = re.compile(r"-?[0-9]+")


class Malformed(Exception):
    pass


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    pos = 0

    def take():
        nonlocal pos
        if pos >= len(lines):
            raise Malformed
        line = lines[pos]
        pos += 1
        toks = line.split(" ")
        toks = [t for t in toks if t != ""]
        if not toks:
            raise Malformed
        return toks

    def matrix():
        d = take()
        if len(d) != 2 or not all(DIM.fullmatch(t) for t in d):
            raise Malformed
        r, c = int(d[0]), int(d[1])
        if r < 1 or c < 1:
            raise Malformed
        rows = []
        for _ in range(r):
            t = take()
            if len(t) != c or not all(ENT.fullmatch(x) for x in t):
                raise Malformed
            rows.append([int(x) for x in t])
        return rows, r, c

    try:
        a, r, c = matrix()
        b, p, q = matrix()
        if pos != len(lines):
            raise Malformed
    except Malformed:
        print("malformed input")
        sys.exit(2)
    if c != p:
        print("dimension mismatch")
        sys.exit(1)
    cols = list(zip(*b))
    out = []
    for row in a:
        out.append(" ".join(str(sum(x * y for x, y in zip(row, col))) for col in cols))
    sys.stdout.write("".join(l + "\n" for l in out))


main()
