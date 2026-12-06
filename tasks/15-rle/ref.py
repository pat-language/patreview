import re
import sys

SYM = r"[!-/:-~]"            # ASCII 33..126 except the digits 0-9
ENC_LINE = re.compile(SYM + "*")
DEC_LINE = re.compile(r"(?:[1-9][0-9]*" + SYM + ")*")
PAIR = re.compile(r"([1-9][0-9]*)(" + SYM + ")")


def encode(line):
    if not ENC_LINE.fullmatch(line):
        return None
    out = []
    i = 0
    while i < len(line):
        j = i
        while j < len(line) and line[j] == line[i]:
            j += 1
        out.append(f"{j - i}{line[i]}")
        i = j
    return "".join(out)


def decode(line):
    if not DEC_LINE.fullmatch(line):
        return None
    return "".join(c * int(n) for n, c in PAIR.findall(line))


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    mode = lines[0] if lines else ""
    if mode not in ("encode", "decode"):
        print("error: unknown mode")
        sys.exit(2)
    f = encode if mode == "encode" else decode
    out = []
    failed = False
    for line in lines[1:]:
        r = f(line)
        if r is None:
            failed = True
            r = "error"
        out.append(r + "\n")
    sys.stdout.write("".join(out))
    sys.exit(1 if failed else 0)


main()
