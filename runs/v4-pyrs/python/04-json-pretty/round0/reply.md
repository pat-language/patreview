```python
import sys

sys.setrecursionlimit(10000)


class PErr(Exception):
    def __init__(self, pos, msg):
        self.pos = pos
        self.msg = msg


def esc_out(s):
    m = {'"': '\\"', '\\': '\\\\', '\b': '\\b', '\f': '\\f',
         '\n': '\\n', '\r': '\\r', '\t': '\\t'}
    return '"' + ''.join(m.get(c, c) for c in s) + '"'


ESC = {'"': '"', '\\': '\\', '/': '/', 'b': '\b', 'f': '\f',
       'n': '\n', 'r': '\r', 't': '\t'}


def parse(t):
    n = len(t)

    def ws(i):
        while i < n and t[i] in " \t\n":
            i += 1
        return i

    def string(i):
        # t[i] == '"'; returns (value, next index)
        i += 1
        out = []
        while True:
            if i >= n:
                raise PErr(i, "")
            c = t[i]
            if c == '"':
                return ''.join(out), i + 1
            if c == '\\':
                i += 1
                if i >= n:
                    raise PErr(i, "")
                if t[i] not in ESC:
                    raise PErr(i, "invalid escape")
                out.append(ESC[t[i]])
                i += 1
                continue
            if ord(c) < 32 or ord(c) == 127:
                raise PErr(i, "control character in string")
            out.append(c)
            i += 1

    def number(i):
        s = i
        if t[i] == '-':
            i += 1
            if i >= n:
                raise PErr(i, "")
            if not t[i].isdigit() or t[i] not in "0123456789":
                raise PErr(i, "invalid number")
        if t[i] == '0':
            i += 1
        else:
            while i < n and t[i] in "0123456789":
                i += 1
        if i < n and t[i] in ".eE0123456789":
            raise PErr(i, "invalid number")
        return ('n', t[s:i]), i

    def literal(i, word):
        for k, ch in enumerate(word):
            p = i + k
            if p >= n:
                raise PErr(p, "")
            if t[p] != ch:
                raise PErr(p, "invalid literal")
        return ('l', word), i + len(word)

    def value(i):
        if i >= n:
            raise PErr(i, "")
        c = t[i]
        if c == '{':
            return obj(i)
        if c == '[':
            return arr(i)
        if c == '"':
            s, j = string(i)
            return ('s', s), j
        if c == '-' or c in "0123456789":
            return number(i)
        if c == 't':
            return literal(i, "true")
        if c == 'f':
            return literal(i, "false")
        if c == 'n':
            return literal(i, "null")
        raise PErr(i, "expected value")

    def obj(i):
        i = ws(i + 1)
        d = {}
        if i < n and t[i] == '}':
            return ('o', d), i + 1
        while True:
            i = ws(i)
            if i >= n:
                raise PErr(i, "")
            if t[i] != '"':
                raise PErr(i, "expected key")
            k, j = string(i)
            if k in d:
                raise PErr(i, "duplicate key " + esc_out(k))
            i = ws(j)
            if i >= n:
                raise PErr(i, "")
            if t[i] != ':':
                raise PErr(i, "expected ':'")
            i = ws(i + 1)
            v, i = value(i)
            d[k] = v
            i = ws(i)
            if i >= n:
                raise PErr(i, "")
            if t[i] == ',':
                i += 1
                continue
            if t[i] == '}':
                return ('o', d), i + 1
            raise PErr(i, "expected ',' or '}'")

    def arr(i):
        i = ws(i + 1)
        a = []
        if i < n and t[i] == ']':
            return ('a', a), i + 1
        while True:
            i = ws(i)
            v, i = value(i)
            a.append(v)
            i = ws(i)
            if i >= n:
                raise PErr(i, "")
            if t[i] == ',':
                i += 1
                continue
            if t[i] == ']':
                return ('a', a), i + 1
            raise PErr(i, "expected ',' or ']'")

    i = ws(0)
    v, i = value(i)
    i = ws(i)
    if i < n:
        raise PErr(i, "trailing content")
    return v


def fmt(v, ind):
    k = v[0]
    if k == 's':
        return esc_out(v[1])
    if k in 'nl':
        return v[1]
    pad = ' ' * ind
    p2 = ' ' * (ind + 2)
    if k == 'a':
        a = v[1]
        if not a:
            return "[]"
        if all(e[0] in 'snl' for e in a):
            return "[" + ", ".join(fmt(e, 0) for e in a) + "]"
        return "[\n" + ",\n".join(p2 + fmt(e, ind + 2) for e in a) + "\n" + pad + "]"
    d = v[1]
    if not d:
        return "{}"
    items = sorted(d.items(), key=lambda kv: kv[0])
    return "{\n" + ",\n".join(p2 + esc_out(key) + ": " + fmt(val, ind + 2)
                              for key, val in items) + "\n" + pad + "}"


def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if data:
        lines.pop()
    else:
        lines = []
    docs = []
    cur = []
    start = 1
    for idx, l in enumerate(lines):
        ln = idx + 1
        if l == '---':
            docs.append((start, ''.join(x + '\n' for x in cur)))
            cur = []
            start = ln + 1
        else:
            cur.append(l)
    docs.append((start, ''.join(x + '\n' for x in cur)))

    outs = []
    bad = False
    for start, text in docs:
        try:
            v = parse(text)
            outs.append(fmt(v, 0) + "\n")
        except PErr as e:
            bad = True
            pos = e.pos
            msg = e.msg
            if pos >= len(text):
                pos = len(text)
                msg = "unexpected end of input"
            line = start + text.count('\n', 0, pos)
            last = text.rfind('\n', 0, pos)
            col = pos - last
            outs.append("error at line %d, column %d: %s\n" % (line, col, msg))
    sys.stdout.write("---\n".join(outs))
    sys.exit(1 if bad else 0)


main()
```