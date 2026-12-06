```python
import sys, re

def main():
    try:
        sys.set_int_max_str_digits(0)
    except Exception:
        pass
    data = sys.stdin.read()
    out = []
    err = False
    num = re.compile(r'-?[0-9]+')
    ops = set('+-*/%^<=>')
    for line in data.split('\n'):
        toks = [t for t in line.split(' ') if t != '']
        if not toks:
            continue
        if len(toks) != 3:
            out.append("error: expected 3 tokens, found %d" % len(toks))
            err = True
            continue
        a, op, b = toks
        if not num.fullmatch(a):
            out.append("error: bad number " + a)
            err = True
            continue
        if op not in ops or len(op) != 1:
            out.append("error: bad operator " + op)
            err = True
            continue
        if not num.fullmatch(b):
            out.append("error: bad number " + b)
            err = True
            continue
        x = int(a)
        y = int(b)
        if op in '/%' and y == 0:
            out.append("error: division by zero")
            err = True
            continue
        if op == '^' and (y < 0 or y > 9999):
            out.append("error: bad exponent")
            err = True
            continue
        if op == '+':
            r = x + y
        elif op == '-':
            r = x - y
        elif op == '*':
            r = x * y
        elif op == '/' or op == '%':
            q, m = divmod(abs(x), abs(y))
            if op == '/':
                r = q if (x < 0) == (y < 0) else -q
            else:
                r = -m if x < 0 else m
        elif op == '^':
            r = x ** y
        elif op == '<':
            r = "true" if x < y else "false"
        elif op == '=':
            r = "true" if x == y else "false"
        else:
            r = "true" if x > y else "false"
        out.append(str(r))
    if out:
        sys.stdout.write("\n".join(out) + "\n")
    sys.exit(1 if err else 0)

main()
```