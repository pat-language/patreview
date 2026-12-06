```python
import sys, re
sys.setrecursionlimit(20000)

SETRE = re.compile(r'^ *([A-Z][1-9][0-9]?) *=(.*)$')
CELLRE = re.compile(r'^[A-Z][1-9][0-9]?$')
REFRE = re.compile(r'^[A-Z]+[0-9]+$')
TOKRE = re.compile(r'\s*(?:(\d+)|([A-Za-z][A-Za-z0-9]*)|([-+*/(),:]))')


class PErr(Exception):
    pass


def tokenize(s):
    toks = []
    i = 0
    n = len(s)
    while True:
        while i < n and s[i] == ' ':
            i += 1
        if i >= n:
            break
        c = s[i]
        if c.isdigit():
            j = i
            while j < n and s[j] in '0123456789':
                j += 1
            toks.append(('n', int(s[i:j])))
            i = j
        elif c.isalpha() and c.isascii():
            j = i
            while j < n and s[j].isascii() and s[j].isalnum():
                j += 1
            toks.append(('w', s[i:j]))
            i = j
        elif c in '+-*/(),:':
            toks.append(('s', c))
            i += 1
        else:
            raise PErr()
    return toks


def key_of(name):
    return (int(name[1:]), ord(name[0]) - 65)


def parse_formula(text):
    toks = tokenize(text)
    pos = [0]
    flag = [False]

    def peek(k=0):
        p = pos[0] + k
        return toks[p] if p < len(toks) else None

    def isym(t, c):
        return t is not None and t[0] == 's' and t[1] == c

    def expr():
        a = term()
        while True:
            t = peek()
            if isym(t, '+') or isym(t, '-'):
                pos[0] += 1
                b = term()
                a = ('bin', t[1], a, b)
            else:
                return a

    def term():
        a = unary()
        while True:
            t = peek()
            if isym(t, '*') or isym(t, '/'):
                pos[0] += 1
                b = unary()
                a = ('bin', t[1], a, b)
            else:
                return a

    def unary():
        if isym(peek(), '-'):
            pos[0] += 1
            return ('neg', unary())
        return primary()

    def refword(w):
        if not REFRE.match(w):
            raise PErr()
        if CELLRE.match(w):
            return key_of(w)
        flag[0] = True
        return None

    def primary():
        t = peek()
        if t is None:
            raise PErr()
        if t[0] == 'n':
            pos[0] += 1
            return ('num', t[1])
        if t[0] == 'w':
            if isym(peek(1), '('):
                if t[1] not in ('SUM', 'MIN', 'MAX', 'COUNT'):
                    raise PErr()
                pos[0] += 2
                args = [arg()]
                while isym(peek(), ','):
                    pos[0] += 1
                    args.append(arg())
                if not isym(peek(), ')'):
                    raise PErr()
                pos[0] += 1
                return ('fn', t[1], args)
            pos[0] += 1
            k = refword(t[1])
            return ('ref', k)
        if isym(t, '('):
            pos[0] += 1
            e = expr()
            if not isym(peek(), ')'):
                raise PErr()
            pos[0] += 1
            return e
        raise PErr()

    def arg():
        t = peek()
        if t is not None and t[0] == 'w' and isym(peek(1), ':'):
            t2 = peek(2)
            if t2 is None or t2[0] != 'w':
                raise PErr()
            pos[0] += 3
            k1 = refword(t[1])
            k2 = refword(t2[1])
            if k1 is None or k2 is None:
                return ('range', [])
            r1, r2 = sorted((k1[0], k2[0]))
            c1, c2 = sorted((k1[1], k2[1]))
            return ('range', [(r, c) for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)])
        return expr()

    e = expr()
    if pos[0] != len(toks):
        raise PErr()
    deps = []

    def collect(x):
        k = x[0]
        if k == 'ref':
            if x[1] is not None:
                deps.append(x[1])
        elif k == 'neg':
            collect(x[1])
        elif k == 'bin':
            collect(x[2]); collect(x[3])
        elif k == 'fn':
            for a in x[2]:
                if a[0] == 'range':
                    deps.extend(a[1])
                else:
                    collect(a)
    if flag[0]:
        return ('err', '#REF')
    collect(e)
    return ('ok', e, deps)


cells = {}
dirty = True
vals = {}
cyc = {}


def compute():
    global dirty, vals, cyc
    dirty = False
    vals = {}
    cyc = {}
    index = {}
    low = {}
    onst = set()
    stack = []
    cnt = [0]

    def deps_of(k):
        c = cells.get(k)
        if c is not None and c[0] == 'ok':
            return c[2]
        return ()

    def strong(v):
        index[v] = low[v] = cnt[0]
        cnt[0] += 1
        stack.append(v)
        onst.add(v)
        for w in deps_of(v):
            if w not in index:
                strong(w)
                low[v] = min(low[v], low[w])
            elif w in onst:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                onst.discard(w)
                comp.append(w)
                if w == v:
                    break
            cs = set(comp)
            bad = len(comp) > 1 or v in deps_of(v)
            if not bad:
                for u in comp:
                    for w in deps_of(u):
                        if w not in cs and cyc.get(w):
                            bad = True
            for u in comp:
                cyc[u] = bad

    for k in list(cells):
        if k not in index:
            strong(k)


def value(k):
    if k in vals:
        return vals[k]
    c = cells[k]
    if c[0] == 'err':
        r = c[1]
    elif cyc.get(k):
        r = '#CYCLE'
    else:
        r = ev(c[1])
    vals[k] = r
    return r


def ev(x):
    t = x[0]
    if t == 'num':
        return x[1]
    if t == 'ref':
        if x[1] not in cells:
            return 0
        return value(x[1])
    if t == 'neg':
        a = ev(x[1])
        return a if isinstance(a, str) else -a
    if t == 'bin':
        a = ev(x[2])
        if isinstance(a, str):
            return a
        b = ev(x[3])
        if isinstance(b, str):
            return b
        o = x[1]
        if o == '+':
            return a + b
        if o == '-':
            return a - b
        if o == '*':
            return a * b
        if b == 0:
            return '#DIV0'
        q = abs(a) // abs(b)
        return q if (a < 0) == (b < 0) else -q
    items = []
    for a in x[2]:
        if a[0] == 'range':
            for k in a[1]:
                if k in cells:
                    items.append(value(k))
        else:
            items.append(ev(a))
    for it in items:
        if isinstance(it, str):
            return it
    f = x[1]
    if f == 'COUNT':
        return len(items)
    if not items:
        return 0
    if f == 'SUM':
        return sum(items)
    if f == 'MIN':
        return min(items)
    return max(items)


def name_of(k):
    return chr(65 + k[1]) + str(k[0])


def main():
    global dirty
    data = sys.stdin.read()
    out = []
    rej = False
    for ln, line in enumerate(data.split('\n'), 1):
        if line.strip(' ') == '':
            continue
        m = SETRE.match(line)
        if m:
            k = key_of(m.group(1))
            try:
                cells[k] = parse_formula(m.group(2))
            except PErr:
                cells[k] = ('err', '#PARSE')
            dirty = True
            continue
        toks = [t for t in line.split(' ') if t]
        if len(toks) == 2 and toks[0] in ('clear', 'print') and CELLRE.match(toks[1]):
            k = key_of(toks[1])
            if toks[0] == 'clear':
                if k in cells:
                    del cells[k]
                    dirty = True
            else:
                if k not in cells:
                    out.append(toks[1] + ' empty')
                else:
                    if dirty:
                        compute()
                    out.append('%s %s' % (toks[1], value(k)))
            continue
        rej = True
        out.append('line %d: bad command' % ln)
    out.append('---')
    if dirty:
        compute()
    for k in sorted(cells):
        out.append('%s %s' % (name_of(k), value(k)))
    sys.stdout.write('\n'.join(out) + '\n')
    sys.exit(1 if rej else 0)


main()
```