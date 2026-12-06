import sys, re

def main():
    data = sys.stdin.read()
    lines = data.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    errs = []
    sections = {}
    cur = None
    hdr = re.compile(r'\[[A-Za-z0-9_.]+\]\Z')
    keyre = re.compile(r'[A-Za-z0-9_]+\Z')
    for i, line in enumerate(lines, 1):
        t = line.strip(" \t")
        if t == "" or t[0] in ";#":
            continue
        if t[0] == "[":
            if hdr.match(t):
                cur = t[1:-1]
                sections.setdefault(cur, {})
            else:
                errs.append(f"line {i}: syntax error")
            continue
        if "=" not in t:
            errs.append(f"line {i}: syntax error")
            continue
        k, v = t.split("=", 1)
        k = k.strip(" \t")
        v = v.strip(" \t")
        if not keyre.match(k):
            errs.append(f"line {i}: syntax error")
            continue
        if cur is None:
            errs.append(f"line {i}: key outside section")
            continue
        if k in sections[cur]:
            errs.append(f"line {i}: duplicate key {k}")
            continue
        if k.endswith("_port"):
            if not (v != "" and all(c in "0123456789" for c in v) and 1 <= int(v) <= 65535):
                errs.append(f"line {i}: invalid port value '{v}'")
                continue
        if k.endswith("_enabled"):
            if v not in ("true", "false"):
                errs.append(f"line {i}: invalid boolean '{v}'")
                continue
        sections[cur][k] = v
    out = list(errs)
    for name in sorted(sections):
        out.append(f"[{name}]")
        for k in sorted(sections[name]):
            out.append(f"{k}={sections[name][k]}")
    if out:
        sys.stdout.write("\n".join(out) + "\n")
    sys.exit(2 if errs else 0)

main()
