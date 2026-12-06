import re
import sys

sys.setrecursionlimit(20000)
NAME = re.compile(r"[A-Za-z0-9_]*")
LENGTH = re.compile(r":([0-9]+(?:\.[0-9]+)?)")


class Invalid(Exception):
    pass


def parse(s):
    pos = 0

    def subtree():
        """Returns (leaves, internal, depth, total length)."""
        nonlocal pos
        leaves = internal = depth = 0
        total = 0.0
        if pos < len(s) and s[pos] == "(":
            pos += 1
            internal = 1
            while True:
                l, i, d, t = subtree()
                leaves += l
                internal += i
                depth = max(depth, d + 1)
                total += t
                if pos < len(s) and s[pos] == ",":
                    pos += 1
                elif pos < len(s) and s[pos] == ")":
                    pos += 1
                    break
                else:
                    raise Invalid
        else:
            leaves = 1
        pos = NAME.match(s, pos).end()
        m = LENGTH.match(s, pos)
        if m:
            total += float(m.group(1))
            pos = m.end()
        return leaves, internal, depth, total

    r = subtree()
    if pos != len(s) - 1 or s[pos] != ";":
        raise Invalid
    return r


def main():
    out = []
    for line in sys.stdin.read().split("\n"):
        if line == "":
            continue
        try:
            l, i, d, t = parse(line)
            out.append(f"leaves={l} internal={i} depth={d} length={t:.4f}\n")
        except Invalid:
            out.append("error\n")
    sys.stdout.write("".join(out))


main()
