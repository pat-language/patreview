```python
import sys, threading

def tokenize(line):
    toks = []
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        if c == ' ':
            i += 1
        elif c.isascii() and c.isdigit():
            j = i
            while j < n and line[j].isascii() and line[j].isdigit():
                j += 1
            toks.append(('int', line[i:j], i + 1))
            i = j
        elif c == '_' or (c.isascii() and c.isalpha()):
            j = i
            while j < n and (line[j] == '_' or (line[j].isascii() and line[j].isalnum())):
                j += 1
            toks.append(('name', line[i:j], i + 1))
            i = j
        elif c in '+-*/%^()=':
            toks.append(('op', c, i + 1))
            i += 1
        else:
            toks.append(('bad', c, i + 1))
            i += 1
    toks.append(('end', '', n + 1))
    return toks

class PErr(Exception):
    def __init__(self, msg):
        self.msg = msg

class EErr(Exception):
    pass

def main():
    variables = {}
    out = []
    bad = False
    data = sys.stdin.read().split('\n')
    if data and data[-1] == '':
        data.pop()
    for line in data:
        if line.strip(' ') == '':
            continue
        toks = tokenize(line)
        pos = 0

        def fail(t):
            if t[0] == 'end':
                raise PErr("error at column %d: unexpected end of input" % t[2])
            if t[0] == 'bad':
                raise PErr("error at column %d: unexpected character '%s'" % (t[2], t[1]))
            raise PErr("error at column %d: unexpected token '%s'" % (t[2], t[1]))

        def isop(t, chars):
            return t[0] == 'op' and t[1] in chars

        def expr():
            nonlocal pos
            l = term()
            while isop(toks[pos], '+-'):
                op = toks[pos][1]
                pos += 1
                r = term()
                l = ('bin', op, l, r)
            return l

        def term():
            nonlocal pos
            l = factor()
            while isop(toks[pos], '*/%'):
                op = toks[pos][1]
                pos += 1
                r = factor()
                l = ('bin', op, l, r)
            return l

        def factor():
            nonlocal pos
            if isop(toks[pos], '-'):
                pos += 1
                return ('neg', factor())
            a = atom()
            if isop(toks[pos], '^'):
                pos += 1
                r = factor()
                return ('bin', '^', a, r)
            return a

        def atom():
            nonlocal pos
            t = toks[pos]
            if t[0] == 'int':
                pos += 1
                return ('int', int(t[1]))
            if t[0] == 'name':
                pos += 1
                return ('name', t[1])
            if isop(t, '('):
                pos += 1
                e = expr()
                if not isop(toks[pos], ')'):
                    fail(toks[pos])
                pos += 1
                return e
            fail(t)

        def form(e):
            k = e[0]
            if k == 'int':
                return str(e[1])
            if k == 'name':
                return e[1]
            if k == 'neg':
                return '(-' + form(e[1]) + ')'
            return '(' + form(e[2]) + ' ' + e[1] + ' ' + form(e[3]) + ')'

        def ev(e):
            k = e[0]
            if k == 'int':
                return e[1]
            if k == 'name':
                if e[1] not in variables:
                    raise EErr("undefined variable " + e[1])
                return variables[e[1]]
            if k == 'neg':
                return -ev(e[1])
            a = ev(e[2])
            b = ev(e[3])
            op = e[1]
            if op == '+':
                return a + b
            if op == '-':
                return a - b
            if op == '*':
                return a * b
            if op == '^':
                if b < 0:
                    raise EErr("negative exponent")
                return a ** b
            if b == 0:
                raise EErr("division by zero")
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            if op == '/':
                return q
            return a - b * q

        try:
            name = None
            if toks[0][0] == 'name' and isop(toks[1], '='):
                name = toks[0][1]
                pos = 2
            tree = expr()
            if toks[pos][0] != 'end':
                fail(toks[pos])
        except PErr as p:
            out.append(p.msg)
            bad = True
            continue
        f = form(tree)
        try:
            v = ev(tree)
        except EErr as e:
            out.append("error: " + str(e))
            bad = True
            continue
        if name is not None:
            variables[name] = v
            out.append("%s := %s = %d" % (name, f, v))
        else:
            out.append("%s = %d" % (f, v))
    sys.stdout.write(''.join(s + '\n' for s in out))
    sys.stdout.flush()
    sys.exit(1 if bad else 0)

sys.setrecursionlimit(200000)
threading.stack_size(512 * 1024 * 1024)
code = []
def run():
    try:
        main()
    except SystemExit as e:
        code.append(e.code)
t = threading.Thread(target=run)
t.start()
t.join()
sys.exit(code[0] if code else 0)
```