```python
import sys
import re

def main():
    data = sys.stdin.read()
    if data == "":
        return 0
    lines = data.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    intre = re.compile(r'-?[0-9]+\Z')
    out = []
    err = False
    for line in lines:
        st = []
        res = None
        for t in line.split(' '):
            if t == "":
                continue
            if intre.match(t):
                st.append(int(t))
            elif t in ('+', '-', '*', '/', '%'):
                if len(st) < 2:
                    res = "error: stack underflow"
                    break
                b = st.pop()
                a = st.pop()
                if t == '+':
                    st.append(a + b)
                elif t == '-':
                    st.append(a - b)
                elif t == '*':
                    st.append(a * b)
                else:
                    if b == 0:
                        res = "error: division by zero"
                        break
                    q = abs(a) // abs(b)
                    if (a < 0) != (b < 0):
                        q = -q
                    st.append(q if t == '/' else a - b * q)
            elif t == 'dup':
                if len(st) < 1:
                    res = "error: stack underflow"
                    break
                st.append(st[-1])
            elif t == 'drop':
                if len(st) < 1:
                    res = "error: stack underflow"
                    break
                st.pop()
            elif t == 'swap':
                if len(st) < 2:
                    res = "error: stack underflow"
                    break
                st[-1], st[-2] = st[-2], st[-1]
            else:
                res = "error: bad token " + t
                break
        if res is None:
            if len(st) == 1:
                res = str(st[0])
            else:
                res = "error: stack has %d items" % len(st)
        if res.startswith("error"):
            err = True
        out.append(res)
    sys.stdout.write("".join(r + "\n" for r in out))
    return 1 if err else 0

sys.exit(main())
```