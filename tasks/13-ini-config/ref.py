import re
import sys

SECTION = re.compile(r"\[([A-Za-z0-9_.]+)\]")
KEY = re.compile(r"[A-Za-z0-9_]+")
PORT = re.compile(r"[0-9]+")
BLANK = " \t"


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    sections = {}
    current = None
    errors = []
    for no, line in enumerate(lines, 1):
        t = line.strip(BLANK)
        if t == "" or t[0] in ";#":
            continue
        if t[0] == "[":
            m = SECTION.fullmatch(t)
            if not m:
                errors.append(f"line {no}: syntax error")
                continue
            current = m.group(1)
            sections.setdefault(current, {})
            continue
        if "=" not in t:
            errors.append(f"line {no}: syntax error")
            continue
        k, v = t.split("=", 1)
        k, v = k.strip(BLANK), v.strip(BLANK)
        if not KEY.fullmatch(k):
            errors.append(f"line {no}: syntax error")
        elif current is None:
            errors.append(f"line {no}: key outside section")
        elif k in sections[current]:
            errors.append(f"line {no}: duplicate key {k}")
        elif k.endswith("_port") and not (PORT.fullmatch(v) and 1 <= int(v) <= 65535):
            errors.append(f"line {no}: invalid port value '{v}'")
        elif k.endswith("_enabled") and v not in ("true", "false"):
            errors.append(f"line {no}: invalid boolean '{v}'")
        else:
            sections[current][k] = v
    out = list(errors)
    for s in sorted(sections):
        out.append(f"[{s}]")
        for k in sorted(sections[s]):
            out.append(f"{k}={sections[s][k]}")
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(2 if errors else 0)


main()
