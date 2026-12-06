Key points: strip each line of spaces/tabs only; the port value must be ASCII digits only (use a character check, not `isdigit`, though input is ASCII anyway). A section that is opened but whose valid header comes after errors still exists. Duplicate-key checks use only stored keys.

Reading from stdin: split on `\n`. If the input ends with `\n`, the last empty piece is dropped.

Note that a line starting with `[` that is invalid gives a syntax error and leaves the current section unchanged. A line starting with `[` is never treated as an entry.

The `_port` check: the value must consist only of digits and be in 1..65535. Leading zeros such as "0080" are digits only with value 80, so they are accepted.

```python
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
```