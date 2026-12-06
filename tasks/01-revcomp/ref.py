import sys

COMP = str.maketrans("ACGTNacgtn", "TGCANtgcan")


def main():
    out = []
    header = None
    parts = []

    def flush():
        if header is None:
            return
        s = "".join(parts).translate(COMP)[::-1]
        out.append(header)
        for i in range(0, len(s), 60):
            out.append(s[i:i + 60])

    for line in sys.stdin.read().split("\n"):
        if line == "":
            continue
        if line.startswith(">"):
            flush()
            header = line
            parts = []
        else:
            parts.append(line)
    flush()
    sys.stdout.write("".join(l + "\n" for l in out))


main()
