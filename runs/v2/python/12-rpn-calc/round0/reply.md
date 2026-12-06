Key details: tokens are split on spaces only, and the integer check must be strict ASCII digits (`str.isdigit` would accept other Unicode digits, though the input is ASCII anyway). Division truncates toward zero, and the remainder is computed as `a - b*q`.

Input is read as lines. If the input is empty there are no lines, so there is no output and the exit code is 0. A final line without a trailing newline is still processed as a line.

```python
import sys

def is_int(t):
    s = t[1:] if t.startswith('-') else t
    return len(s) > 0 and all('0' <= c <= '9' for c in s)

def evaluate(line):
    st = []
    for t in line.split(' '):
        if t == '':
            continue
        if is_int(t):
            st.append(int(t))
        elif t in ('+', '-', '*', '/', '%'):
            if len(st) < 2:
                return "error: stack underflow", True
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
                    return "error: division by zero", True
                q = abs(a) // abs(b)
                if (a < 0) != (b < 0):
                    q = -q
                if t == '/':
                    st.append(q)
                else:
                    st.append(a - b * q)
        elif t == 'dup':
            if not st:
                return "error: stack underflow", True
            st.append(st[-1])
        elif t == 'swap':
            if len(st) < 2:
                return "error: stack underflow", True
            st[-1], st[-2] = st[-2], st[-1]
        elif t == 'drop':
            if not st:
                return "error: stack underflow", True
            st.pop()
        else:
            return "error: bad token " + t, True
    if len(st) == 1:
        return str(st[0]), False
    return "error: stack has %d items" % len(st), True

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    out = []
    err = False
    for ln in lines:
        ln = ln.rstrip('\r')
        r, e = evaluate(ln)
        out.append(r)
        err = err or e
    if out:
        sys.stdout.write('\n'.join(out) + '\n')
    sys.exit(1 if err else 0)

main()
```