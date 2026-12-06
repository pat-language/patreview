```python
import sys
import re
from itertools import groupby

SYM = r"[!-/:-~]"
ENC = re.compile(SYM + "*")
DEC = re.compile("(?:[1-9][0-9]*" + SYM + ")*")
PAIR = re.compile("([1-9][0-9]*)(" + SYM + ")")


def main():
    data = sys.stdin.read()
    parts = data.split("\n")
    if parts and parts[-1] == "":
        parts.pop()
    if not parts or parts[0] not in ("encode", "decode"):
        print("error: unknown mode")
        sys.exit(2)
    mode = parts[0]
    out = []
    bad = False
    for line in parts[1:]:
        if mode == "encode":
            if ENC.fullmatch(line) is None:
                out.append("error")
                bad = True
            else:
                out.append("".join(str(len(list(g))) + k for k, g in groupby(line)))
        else:
            if DEC.fullmatch(line) is None:
                out.append("error")
                bad = True
            else:
                out.append("".join(m.group(2) * int(m.group(1)) for m in PAIR.finditer(line)))
    sys.stdout.write("".join(s + "\n" for s in out))
    sys.exit(1 if bad else 0)


main()
```