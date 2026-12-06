import sys

sys.setrecursionlimit(100000)

KW = {"let", "print", "if", "else", "end", "while", "func", "return", "and", "or", "not"}
OPS2 = {"==", "!=", "<=", ">="}
OPS1 = set("<>=+-*/%(),")


class SynErr(Exception):
    pass


class RTError(Exception):
    def __init__(self, msg):
        self.msg = msg


def tokenize(s):
    toks = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == ' ':
            i += 1
        elif c.isascii() and (c.isalnum() or c == '_'):
            j = i
            while j < n and s[j].isascii() and (s[j].isalnum() or s[j] == '_'):
                j += 1
            w = s[i:j]
            if w.isdigit():
                toks.append(('int', int(w)))
            elif w[0].isdigit():
                raise SynErr()
            elif w in KW:
                toks.append(('kw', w))
            else:
                toks.append(('name', w))
            i = j
        elif s[i:i + 2] in OPS2:
            toks.append(('op', s[i:i + 2]))
            i += 2
        elif c in OPS1:
            toks.append(('op', c))
            i += 1
        else:
            raise SynErr()
    return toks


class Parser:
    def __init__(self, toks):
        self.t = toks
        self.p = 0

    def peek(self):
        return self.t[self.p] if self.p < len(self.t) else (None, None)

    def next(self):
        if self.p >= len(self.t):
            raise SynErr()
        tk = self.t[self.p]
        self.p += 1
        return tk

    def isop(self, v):
        return self.peek() == ('op', v)

    def iskw(self, v):
        return self.peek() == ('kw', v)

    def expect_op(self, v):
        if not self.isop(v):
            raise SynErr()
        self.p += 1

    def name(self):
        tk = self.next()
        if tk[0] != 'name':
            raise SynErr()
        return tk[1]

    def done(self):
        if self.p != len(self.t):
            raise SynErr()

    def expr(self):
        l = self.and_()
        while self.iskw('or'):
            self.p += 1
            r = self.and_()
            l = ('or', l, r)
        return l

    def and_(self):
        l = self.not_()
        while self.iskw('and'):
            self.p += 1
            r = self.not_()
            l = ('and', l, r)
        return l

    def not_(self):
        if self.iskw('not'):
            self.p += 1
            return ('not', self.not_())
        return self.compare()

    def compare(self):
        l = self.sum()
        tk = self.peek()
        if tk[0] == 'op' and tk[1] in ("==", "!=", "<", "<=", ">", ">="):
            self.p += 1
            r = self.sum()
            return ('bin', tk[1], l, r)
        return l

    def sum(self):
        l = self.product()
        while True:
            tk = self.peek()
            if tk[0] == 'op' and tk[1] in "+-" and len(tk[1]) == 1:
                self.p += 1
                r = self.product()
                l = ('bin', tk[1], l, r)
            else:
                return l

    def product(self):
        l = self.unary()
        while True:
            tk = self.peek()
            if tk[0] == 'op' and tk[1] in ("*", "/", "%"):
                self.p += 1
                r = self.unary()
                l = ('bin', tk[1], l, r)
            else:
                return l

    def args(self):
        # after '(' consumed
        a = []
        if self.isop(')'):
            self.p += 1
            return a
        a.append(self.expr())
        while self.isop(','):
            self.p += 1
            a.append(self.expr())
        self.expect_op(')')
        return a

    def unary(self):
        tk = self.next()
        if tk == ('op', '-'):
            return ('neg', self.unary())
        if tk[0] == 'int':
            return ('int', tk[1])
        if tk[0] == 'name':
            if self.isop('('):
                self.p += 1
                return ('call', tk[1], self.args())
            return ('var', tk[1])
        if tk == ('op', '('):
            e = self.expr()
            self.expect_op(')')
            return e
        raise SynErr()


def parse_stmt(toks):
    P = Parser(toks)
    tk = P.next()
    if tk[0] == 'kw':
        k = tk[1]
        if k == 'let':
            nm = P.name()
            P.expect_op('=')
            e = P.expr()
            P.done()
            return ('let', nm, e)
        if k == 'print':
            es = [P.expr()]
            while P.isop(','):
                P.p += 1
                es.append(P.expr())
            P.done()
            return ('print', es)
        if k in ('if', 'while'):
            e = P.expr()
            P.done()
            return (k, e)
        if k in ('else', 'end'):
            P.done()
            return (k,)
        if k == 'func':
            nm = P.name()
            P.expect_op('(')
            ps = []
            if P.isop(')'):
                P.p += 1
            else:
                ps.append(P.name())
                while P.isop(','):
                    P.p += 1
                    ps.append(P.name())
                P.expect_op(')')
            P.done()
            return ('func', nm, ps)
        if k == 'return':
            e = P.expr()
            P.done()
            return ('return', e)
        raise SynErr()
    if tk[0] == 'name':
        if P.isop('='):
            P.p += 1
            e = P.expr()
            P.done()
            return ('assign', tk[1], e)
        if P.isop('('):
            P.p += 1
            a = P.args()
            P.done()
            return ('callst', tk[1], a)
    raise SynErr()


def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    stmts = []  # (lineno, stmt)
    endof = {}
    elseof = {}
    funcs = {}
    stack = []  # (kind, idx, lineno, haselse)
    for ln, raw in enumerate(lines, 1):
        h = raw.find('#')
        if h >= 0:
            raw = raw[:h]
        if raw.strip(' ') == '':
            continue
        try:
            st = parse_stmt(tokenize(raw))
        except SynErr:
            print("line %d: syntax error" % ln)
            sys.exit(2)
        idx = len(stmts)
        k = st[0]
        err = None
        if k == 'func':
            if stack:
                err = "nested func"
            elif st[1] in funcs:
                err = "duplicate func " + st[1]
            else:
                seen = set()
                for p in st[2]:
                    if p in seen:
                        err = "duplicate parameter " + p
                        break
                    seen.add(p)
            if err is None:
                funcs[st[1]] = (st[2], idx)
        elif k == 'return':
            if not any(b[0] == 'func' for b in stack):
                err = "return outside func"
        elif k == 'else':
            if not stack or stack[-1][0] != 'if' or stack[-1][3]:
                err = "unexpected else"
        elif k == 'end':
            if not stack:
                err = "unexpected end"
        if err:
            print("line %d: %s" % (ln, err))
            sys.exit(2)
        if k in ('if', 'while', 'func'):
            stack.append([k, idx, ln, False])
        elif k == 'else':
            stack[-1][3] = True
            elseof[stack[-1][1]] = idx
        elif k == 'end':
            b = stack.pop()
            endof[b[1]] = idx
        stmts.append((ln, st))
    if stack:
        print("line %d: missing end" % stack[-1][2])
        sys.exit(2)

    out = []
    cur = [0]
    depth = [0]

    def ev(e, sc):
        k = e[0]
        if k == 'int':
            return e[1]
        if k == 'var':
            if e[1] not in sc:
                raise RTError("undefined variable " + e[1])
            return sc[e[1]]
        if k == 'neg':
            return -ev(e[1], sc)
        if k == 'not':
            return 1 if ev(e[1], sc) == 0 else 0
        if k == 'and':
            if ev(e[1], sc) == 0:
                return 0
            return 1 if ev(e[2], sc) != 0 else 0
        if k == 'or':
            if ev(e[1], sc) != 0:
                return 1
            return 1 if ev(e[2], sc) != 0 else 0
        if k == 'bin':
            op = e[1]
            a = ev(e[2], sc)
            b = ev(e[3], sc)
            if op == '+':
                return a + b
            if op == '-':
                return a - b
            if op == '*':
                return a * b
            if op == '/' or op == '%':
                if b == 0:
                    raise RTError("division by zero")
                q = abs(a) // abs(b)
                if (a < 0) != (b < 0):
                    q = -q
                return q if op == '/' else a - b * q
            if op == '==':
                return 1 if a == b else 0
            if op == '!=':
                return 1 if a != b else 0
            if op == '<':
                return 1 if a < b else 0
            if op == '<=':
                return 1 if a <= b else 0
            if op == '>':
                return 1 if a > b else 0
            if op == '>=':
                return 1 if a >= b else 0
        if k == 'call':
            return call(e[1], e[2], sc)
        raise RuntimeError

    def call(name, args, sc):
        if name not in funcs:
            raise RTError("undefined function " + name)
        params, di = funcs[name]
        if len(params) != len(args):
            raise RTError("wrong number of arguments for " + name)
        depth[0] += 1
        vals = [ev(a, sc) for a in args]
        if depth[0] >= 50:
            raise RTError("stack overflow")
        saved = cur[0]
        r = run(di + 1, endof[di], dict(zip(params, vals)))
        depth[0] -= 1
        cur[0] = saved
        return 0 if r is None else r

    def run(lo, hi, sc):
        i = lo
        while i < hi:
            ln, st = stmts[i]
            cur[0] = ln
            k = st[0]
            if k == 'let':
                sc[st[1]] = ev(st[2], sc)
            elif k == 'assign':
                v = ev(st[2], sc)
                if st[1] not in sc:
                    raise RTError("undefined variable " + st[1])
                sc[st[1]] = v
            elif k == 'callst':
                call(st[1], st[2], sc)
            elif k == 'print':
                vs = [ev(x, sc) for x in st[1]]
                out.append(" ".join(str(v) for v in vs))
            elif k == 'if':
                c = ev(st[1], sc)
                en = endof[i]
                el = elseof.get(i)
                r = None
                if c != 0:
                    r = run(i + 1, el if el is not None else en, sc)
                elif el is not None:
                    r = run(el + 1, en, sc)
                if r is not None:
                    return r
                i = en
            elif k == 'while':
                en = endof[i]
                while True:
                    cur[0] = ln
                    if ev(st[1], sc) == 0:
                        break
                    r = run(i + 1, en, sc)
                    if r is not None:
                        return r
                i = en
            elif k == 'func':
                i = endof[i]
            elif k == 'return':
                return ev(st[1], sc)
            i += 1
        return None

    code = 0
    try:
        run(0, len(stmts), {})
    except RTError as e:
        out.append("line %d: %s" % (cur[0], e.msg))
        code = 1
    if out:
        sys.stdout.write("\n".join(out) + "\n")
    sys.exit(code)


main()
