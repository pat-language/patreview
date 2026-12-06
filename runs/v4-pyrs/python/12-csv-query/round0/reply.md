```python
import sys, re
from fractions import Fraction

KW = {"SELECT","WHERE","GROUP","BY","ORDER","ASC","DESC","LIMIT","AND","OR","NOT","COUNT","SUM","MIN","MAX","AVG"}
AGG = {"COUNT","SUM","MIN","MAX","AVG"}
NAME = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')
INTRE = re.compile(r'-?[0-9]+')

class SynErr(Exception):
    pass

def parse_row(line):
    fields = []
    i = 0
    n = len(line)
    while True:
        if i < n and line[i] == '"':
            i += 1
            buf = []
            closed = False
            while i < n:
                c = line[i]
                if c == '"':
                    if i + 1 < n and line[i+1] == '"':
                        buf.append('"'); i += 2
                    else:
                        i += 1; closed = True; break
                else:
                    buf.append(c); i += 1
            if not closed:
                return None
            fields.append(''.join(buf))
            if i < n and line[i] != ',':
                return None
        else:
            j = i
            while j < n and line[j] != ',':
                if line[j] == '"':
                    return None
                j += 1
            fields.append(line[i:j])
            i = j
        if i >= n:
            break
        i += 1  # skip comma
        if i >= n:
            fields.append('')
            break
    return fields

def tokenize(q):
    toks = []
    i = 0
    n = len(q)
    while i < n:
        c = q[i]
        if c == ' ':
            i += 1; continue
        m = NAME.match(q, i)
        if m:
            w = m.group()
            if w.upper() in KW:
                toks.append(('kw', w.upper(), w))
            else:
                toks.append(('word', w, w))
            i = m.end(); continue
        if c.isdigit() or (c == '-' and i + 1 < n and q[i+1].isdigit()):
            j = i + 1
            while j < n and q[j].isdigit():
                j += 1
            toks.append(('int', int(q[i:j]), q[i:j]))
            i = j; continue
        if c == "'":
            j = i + 1
            buf = []
            ok = False
            while j < n:
                if q[j] == "'":
                    if j + 1 < n and q[j+1] == "'":
                        buf.append("'"); j += 2
                    else:
                        ok = True; j += 1; break
                else:
                    buf.append(q[j]); j += 1
            if not ok:
                return "error: unterminated string"
            toks.append(('str', ''.join(buf), q[i:j]))
            i = j; continue
        if q[i:i+2] in ('<=', '>=', '!='):
            toks.append(('sym', q[i:i+2], q[i:i+2])); i += 2; continue
        if c in '=<>(),*':
            toks.append(('sym', c, c)); i += 1; continue
        return "error: unexpected character " + c
    return toks

def run_query(q, cols, types, rows):
    toks = tokenize(q)
    if isinstance(toks, str):
        return toks
    colidx = {c: i for i, c in enumerate(cols)}
    problems = []
    direct = []  # (pos, name)
    p = [0]
    def peek():
        return toks[p[0]] if p[0] < len(toks) else None
    def fail():
        t = peek()
        raise SynErr(t[2] if t else 'end')
    def isk(v):
        t = peek()
        return t is not None and t[0] == 'kw' and t[1] == v
    def iss(v):
        t = peek()
        return t is not None and t[0] == 'sym' and t[1] == v
    def ek(v):
        if not isk(v): fail()
        p[0] += 1
    def es(v):
        if not iss(v): fail()
        p[0] += 1
    def column():
        t = peek()
        if t is None or t[0] != 'word': fail()
        pos = p[0]
        p[0] += 1
        if t[1] not in colidx:
            problems.append((pos, "error: unknown column " + t[1]))
        return pos, t[1]
    def item(isdirect=True):
        t = peek()
        if t is None: fail()
        if t[0] == 'word':
            pos, name = column()
            direct.append((pos, name))
            return ('col', name)
        if t[0] == 'kw' and t[1] in AGG:
            f = t[1]; pos = p[0]; p[0] += 1
            es('(')
            if f == 'COUNT':
                es('*')
                es(')')
                return ('agg', 'COUNT', None)
            cpos, name = column()
            es(')')
            if name in colidx and types[colidx[name]] == 'text' and f in ('SUM', 'AVG'):
                problems.append((pos, "error: cannot %s text column %s" % (f, name)))
            return ('agg', f, name)
        fail()
    def operand():
        t = peek()
        if t is None: fail()
        if t[0] == 'word':
            pos, name = column()
            ty = types[colidx[name]] if name in colidx else None
            return ('col', name), ty
        if t[0] == 'int':
            p[0] += 1
            return ('lit', t[1]), 'integer'
        if t[0] == 'str':
            p[0] += 1
            return ('lit', t[1]), 'text'
        fail()
    def neg():
        if isk('NOT'):
            p[0] += 1
            return ('not', neg())
        if iss('('):
            p[0] += 1
            c = cond()
            es(')')
            return c
        l, lt = operand()
        t = peek()
        if t is None or t[0] != 'sym' or t[1] not in ('=', '!=', '<', '<=', '>', '>='):
            fail()
        pos = p[0]; p[0] += 1
        r, rt = operand()
        if lt and rt and lt != rt:
            problems.append((pos, "error: cannot compare %s and %s" % (lt, rt)))
        return ('cmp', t[1], l, r)
    def conj():
        a = neg()
        while isk('AND'):
            p[0] += 1
            a = ('and', a, neg())
        return a
    def cond():
        a = conj()
        while isk('OR'):
            p[0] += 1
            a = ('or', a, conj())
        return a
    try:
        ek('SELECT')
        items = [item()]
        while iss(','):
            p[0] += 1
            items.append(item())
        where = None
        if isk('WHERE'):
            p[0] += 1
            where = cond()
        group = None
        if isk('GROUP'):
            p[0] += 1
            ek('BY')
            pos, group = column()
        keys = []
        if isk('ORDER'):
            p[0] += 1
            ek('BY')
            while True:
                it = item()
                desc = False
                if isk('ASC'):
                    p[0] += 1
                elif isk('DESC'):
                    p[0] += 1; desc = True
                keys.append((it, desc))
                if iss(','):
                    p[0] += 1
                else:
                    break
        limit = None
        if isk('LIMIT'):
            p[0] += 1
            t = peek()
            if t is None or t[0] != 'int' or t[2].startswith('-'):
                fail()
            limit = t[1]
            p[0] += 1
        if peek() is not None:
            fail()
    except SynErr as e:
        return "error: syntax error at " + str(e)
    allitems = items + [k[0] for k in keys]
    aggregated = group is not None or any(i[0] == 'agg' for i in allitems)
    if aggregated:
        for pos, name in direct:
            if name in colidx and name != group:
                problems.append((pos, "error: column %s is not grouped" % name))
    if problems:
        return min(problems, key=lambda x: x[0])[1]

    def val(o, row):
        if o[0] == 'col':
            return row[colidx[o[1]]]
        return o[1]
    def ev(c, row):
        k = c[0]
        if k == 'or': return ev(c[1], row) or ev(c[2], row)
        if k == 'and': return ev(c[1], row) and ev(c[2], row)
        if k == 'not': return not ev(c[1], row)
        a = val(c[2], row); b = val(c[3], row); op = c[1]
        if op == '=': return a == b
        if op == '!=': return a != b
        if op == '<': return a < b
        if op == '<=': return a <= b
        if op == '>': return a > b
        return a >= b
    frows = [r for r in rows if where is None or ev(where, r)]
    if not aggregated:
        groups = [[r] for r in frows]
    elif group is not None:
        d = {}
        gi = colidx[group]
        for r in frows:
            d.setdefault(r[gi], []).append(r)
        groups = list(d.values())
    else:
        groups = [frows]
    def evitem(it, g):
        if it[0] == 'col':
            return g[0][colidx[it[1]]]
        f, name = it[1], it[2]
        if f == 'COUNT': return len(g)
        if f == 'SUM':
            return sum(r[colidx[name]] for r in g)
        if not g: return None
        vs = [r[colidx[name]] for r in g]
        if f == 'MIN': return min(vs)
        if f == 'MAX': return max(vs)
        return Fraction(sum(vs), len(g))
    res = []
    for g in groups:
        res.append((g, [evitem(it, g) for it in items], [evitem(k[0], g) for k in keys]))
    for ki in range(len(keys) - 1, -1, -1):
        res.sort(key=lambda x: x[2][ki], reverse=keys[ki][1])
    if limit is not None:
        res = res[:limit]
    def name_of(it):
        if it[0] == 'col': return it[1]
        return it[1] + "(" + (it[2] if it[2] is not None else '*') + ")"
    def fmt(v, it):
        if v is None: return 'NULL'
        if it[0] == 'agg' and it[1] == 'AVG':
            num = abs(v.numerator) * 100
            den = v.denominator
            qq = (2 * num + den) // (2 * den)
            s = "%d.%02d" % (qq // 100, qq % 100)
            if v < 0 and qq != 0:
                s = '-' + s
            return s
        return str(v)
    out = [",".join(name_of(it) for it in items)]
    for g, vals, _ in res:
        out.append(",".join(fmt(v, it) for v, it in zip(vals, items)))
    return "\n".join(out)

def main():
    data = sys.stdin.read()
    if data == '':
        print("error: line 1: bad header"); sys.exit(2)
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    cols = lines[0].split(',')
    ok = True
    for c in cols:
        if not NAME.fullmatch(c) or c.upper() in KW:
            ok = False
    if len(set(cols)) != len(cols):
        ok = False
    if not ok:
        print("error: line 1: bad header"); sys.exit(2)
    sep = None
    for i in range(1, len(lines)):
        if lines[i] == '---':
            sep = i; break
    if sep is None:
        print("error: missing separator"); sys.exit(2)
    raw = []
    for i in range(1, sep):
        f = parse_row(lines[i])
        if f is None or len(f) != len(cols):
            print("error: line %d: bad row" % (i + 1)); sys.exit(2)
        raw.append(f)
    types = []
    for j in range(len(cols)):
        if all(INTRE.fullmatch(r[j]) for r in raw):
            types.append('integer')
        else:
            types.append('text')
    rows = []
    for r in raw:
        rows.append([int(r[j]) if types[j] == 'integer' else r[j] for j in range(len(cols))])
    outs = []
    anyerr = False
    for line in lines[sep + 1:]:
        if line.strip(' ') == '':
            continue
        res = run_query(line, cols, types, rows)
        if res.startswith("error: "):
            anyerr = True
        outs.append(res)
    if outs:
        sys.stdout.write("\n\n".join(outs) + "\n")
    sys.exit(1 if anyerr else 0)

main()
```