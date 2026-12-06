import sys

def is_int(t):
    s = t[1:] if t.startswith('-') else t
    return len(s) > 0 and all(c in '0123456789' for c in s)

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
                st.append(q if t == '/' else a - a * q)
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
    if not data:
        return 0
    lines = data.split('\n')
    if data.endswith('\n'):
        lines.pop()
    out = []
    bad = False
    for ln in lines:
        r, e = evaluate(ln)
        out.append(r)
        bad = bad or e
    sys.stdout.write('\n'.join(out) + '\n')
    return 1 if bad else 0

sys.exit(main())
