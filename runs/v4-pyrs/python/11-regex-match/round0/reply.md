```python
import sys

ESC = set("\\.[]()*+?|^$-")

class PErr(Exception):
    def __init__(self, col, msg):
        self.col = col
        self.msg = msg

def parse(p):
    n = len(p)
    pos = [0]

    def read_esc(i):
        if i + 1 >= n:
            raise PErr(i + 1, "trailing backslash")
        if p[i + 1] not in ESC:
            raise PErr(i + 1, "bad escape")
        return p[i + 1]

    def readchar(j):
        c = p[j]
        if c == '-':
            raise PErr(j + 1, "bad class")
        if c == '\\':
            return read_esc(j), j + 2
        return c, j + 1

    def parse_class(i):
        j = i + 1
        neg = False
        if j < n and p[j] == '^':
            neg = True
            j += 1
        items = []
        while True:
            if j >= n:
                raise PErr(i + 1, "unterminated class")
            if p[j] == ']':
                if not items:
                    raise PErr(i + 1, "empty class")
                j += 1
                break
            xs = j
            x, j = readchar(j)
            if j < n and p[j] == '-':
                dash = j
                k = j + 1
                if k >= n:
                    raise PErr(i + 1, "unterminated class")
                if p[k] == ']':
                    raise PErr(dash + 1, "bad class")
                y, j = readchar(k)
                if ord(y) < ord(x):
                    raise PErr(xs + 1, "bad range")
                items.append((ord(x), ord(y)))
            else:
                items.append((ord(x), ord(x)))
        pos[0] = j
        return ('set', neg, items)

    def parse_alt(depth, opencol):
        branches = []
        while True:
            pieces = []
            ok = False
            while True:
                i = pos[0]
                if i >= n:
                    break
                c = p[i]
                if c == '|':
                    break
                if c == ')':
                    if depth == 0:
                        raise PErr(i + 1, "unmatched )")
                    break
                if c in '*+?':
                    if not ok:
                        raise PErr(i + 1, "nothing to repeat")
                    k = {'*': 'star', '+': 'plus', '?': 'opt'}[c]
                    pieces[-1] = (k, pieces[-1])
                    ok = False
                    pos[0] = i + 1
                    continue
                if c == '^':
                    pieces.append(('bol',))
                    ok = False
                    pos[0] = i + 1
                elif c == '$':
                    pieces.append(('eol',))
                    ok = False
                    pos[0] = i + 1
                elif c == '(':
                    pos[0] = i + 1
                    node = parse_alt(depth + 1, i + 1)
                    pieces.append(node)
                    ok = True
                elif c == '.':
                    pieces.append(('set', True, []))
                    ok = True
                    pos[0] = i + 1
                elif c == '[':
                    pieces.append(parse_class(i))
                    ok = True
                elif c == '\\':
                    ch = read_esc(i)
                    pieces.append(('set', False, [(ord(ch), ord(ch))]))
                    ok = True
                    pos[0] = i + 2
                else:
                    pieces.append(('set', False, [(ord(c), ord(c))]))
                    ok = True
                    pos[0] = i + 1
            branches.append(('cat', pieces))
            i = pos[0]
            if i < n and p[i] == '|':
                pos[0] = i + 1
                continue
            break
        if depth > 0:
            if pos[0] >= n:
                raise PErr(opencol, "unmatched (")
            pos[0] += 1  # consume ')'
        return ('alt', branches)

    return parse_alt(0, 0)

def ev(node, S, s):
    t = node[0]
    if t == 'set':
        neg, items = node[1], node[2]
        r = set()
        for q in S:
            if q < len(s):
                o = ord(s[q])
                m = any(a <= o <= b for a, b in items)
                if m != neg:
                    r.add(q + 1)
        return r
    if t == 'cat':
        for ch in node[1]:
            S = ev(ch, S, s)
            if not S:
                break
        return S
    if t == 'alt':
        r = set()
        for ch in node[1]:
            r |= ev(ch, S, s)
        return r
    if t == 'bol':
        return {q for q in S if q == 0}
    if t == 'eol':
        return {q for q in S if q == len(s)}
    if t == 'opt':
        return S | ev(node[1], S, s)
    if t in ('star', 'plus'):
        res = set(S) if t == 'star' else ev(node[1], S, s)
        fr = set(res)
        while fr:
            new = ev(node[1], fr, s) - res
            res |= new
            fr = new
        return res

def main():
    data = sys.stdin.read().split('\n')
    if data and data[-1] == '':
        data.pop()
    out = []
    bad = False
    root = None
    err = False
    for line in data:
        if line.startswith('/') and len(line) >= 2:
            out.append(line)
            pat = line[1:-1]
            try:
                root = parse(pat)
                err = False
            except PErr as e:
                err = True
                bad = True
                out.append("error: column %d: %s" % (e.col, e.msg))
        else:
            if err or root is None:
                continue
            s = line
            res = None
            for st in range(len(s) + 1):
                e = ev(root, {st}, s)
                if e:
                    res = (st, max(e))
                    break
            if res:
                out.append("%d %d [%s]" % (res[0], res[1], s[res[0]:res[1]]))
            else:
                out.append("no match")
    sys.stdout.write(''.join(l + '\n' for l in out))
    sys.exit(1 if bad else 0)

main()
```