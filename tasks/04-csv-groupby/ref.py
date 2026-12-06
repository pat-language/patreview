import re
import sys

KEY = re.compile(r"[A-Za-z0-9_]+")
VAL = re.compile(r"-?[0-9]{1,9}")


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    groups = {}
    skipped = 0
    for no, line in enumerate(lines[1:], 2):
        if line == "":
            continue
        parts = line.split(",")
        if len(parts) == 2 and KEY.fullmatch(parts[0]) and VAL.fullmatch(parts[1]):
            groups.setdefault(parts[0], []).append(int(parts[1]))
        else:
            skipped += 1
            print(f"line {no}: malformed: {line!r}", file=sys.stderr)
    out = []
    for key in sorted(groups):
        v = sorted(groups[key])
        n = len(v)
        mean = sum(v) / n
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        out.append(f"{key}\t{n}\t{mean:.2f}\t{med:.2f}\n")
    out.append(f"skipped {skipped}\n")
    sys.stdout.write("".join(out))


main()
