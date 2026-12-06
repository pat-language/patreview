import sys

SEQ = set("ACGTN")


def well_formed(rec):
    if len(rec) < 4:
        return False
    h, s, p, q = rec
    return (h.startswith("@") and set(s) <= SEQ and p.startswith("+")
            and len(q) == len(s) and all(33 <= ord(c) <= 126 for c in q))


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    minlen, minq = map(int, lines[0].split())
    out = []
    kept = total = 0
    i, r = 1, 0
    while i < len(lines):
        r += 1
        rec = lines[i:i + 4]
        i += 4
        if not well_formed(rec):
            sys.stdout.write("".join(out))
            print(f"error: malformed record {r}", file=sys.stderr)
            sys.exit(2)
        total += 1
        h, s, _, q = rec
        L = len(s)
        if L >= minlen and sum(ord(c) - 33 for c in q) >= minq * L:
            kept += 1
            out.append(f"{h}\n{s}\n+\n{q}\n")
    sys.stdout.write("".join(out))
    print(f"kept {kept} of {total}", file=sys.stderr)


main()
