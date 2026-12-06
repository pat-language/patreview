```python
import sys
from bisect import bisect_left

def main():
    s = sys.stdin.read()
    n = len(s)
    nl = [i for i, c in enumerate(s) if c == '\n']

    def pos(i):
        k = bisect_left(nl, i)
        ls = nl[k-1] + 1 if k > 0 else 0
        return k + 1, i - ls + 1

    def err(i, m):
        l, c = pos(i)
        print("error at %d:%d: %s" % (l, c, m))
        sys.exit(1)

    kws = set("if else while for do return switch case".split())
    two = set("== != <= >= && || ++ -- += -= *= /= %= << >> ->".split())
    one = set("+-*/%=<>!&|^~?:.(){}[];,")
    toks = []  # [kind,text,sline,eline]
    stack = []
    pairs = {')': '(', ']': '[', '}': '{'}
    i = 0
    while i < n:
        c = s[i]
        if c == ' ' or c == '\n':
            i += 1
            continue
        if s.startswith('//', i):
            j = s.find('\n', i)
            if j < 0:
                j = n
            kind = 'lc'
        elif s.startswith('/*', i):
            j = s.find('*/', i + 2)
            if j < 0:
                err(i, "unterminated comment")
            j += 2
            kind = 'bc'
        elif c == '"':
            j = i + 1
            while True:
                if j >= n or s[j] == '\n':
                    err(i, "unterminated string")
                if s[j] == '\\':
                    if j + 1 >= n or s[j+1] == '\n':
                        err(i, "unterminated string")
                    j += 2
                elif s[j] == '"':
                    j += 1
                    break
                else:
                    j += 1
            kind = 'str'
        elif c.isalpha() and c.isascii() or c == '_':
            j = i
            while j < n and (s[j].isalnum() and s[j].isascii() or s[j] == '_'):
                j += 1
            kind = 'kw' if s[i:j] in kws else 'id'
        elif c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            kind = 'int'
        elif s[i:i+2] in two:
            j = i + 2
            kind = 'op'
        elif c in one:
            j = i + 1
            kind = 'op'
        else:
            err(i, "unexpected character '%s'" % c)
        text = s[i:j]
        if kind == 'op':
            if c in '([{':
                stack.append((c, i))
            elif c in ')]}':
                if not stack or stack[-1][0] != pairs[c]:
                    err(i, "unexpected '%s'" % c)
                stack.pop()
        sl = pos(i)[0]
        toks.append([kind, text, sl, sl + text.count('\n')])
        i = j
    if stack:
        err(stack[-1][1], "unclosed '%s'" % stack[-1][0])

    # classification
    m = len(toks)
    unary = [False] * m
    postfix = [False] * m
    prev_end = False
    for k, t in enumerate(toks):
        kind, text = t[0], t[1]
        if kind in ('lc', 'bc'):
            continue
        if kind == 'op':
            if text in ('++', '--'):
                if prev_end:
                    postfix[k] = True
                else:
                    unary[k] = True
            elif text in ('+', '-', '*', '&'):
                unary[k] = not prev_end
            elif text in ('!', '~'):
                unary[k] = True
        prev_end = (kind in ('id', 'int', 'str') or text in (')', ']') and kind == 'op'
                    or postfix[k])

    def iscomment(t):
        return t[0] in ('lc', 'bc')

    lines = []
    depth = 0
    brk = True
    br = []
    prev = -1

    def space(p, t):
        P, T = toks[p], toks[t]
        if iscomment(P) or iscomment(T):
            return True
        if T[0] == 'op' and (T[1] in (';', ',', ')', ']', '.', '->') or postfix[t]):
            return False
        if P[0] == 'op' and (P[1] in ('(', '[', '.', '->') or unary[p]):
            return False
        if T[0] == 'op' and T[1] in ('(', '[') and (
                P[0] == 'id' or (P[0] == 'op' and P[1] in (')', ']'))):
            return False
        return True

    for k, t in enumerate(toks):
        kind, text = t[0], t[1]
        if iscomment(t):
            if prev >= 0 and toks[prev][3] == t[2]:
                trailing = True
            else:
                trailing = False
            if trailing:
                lines[-1] += (' ' if space(prev, k) else '') + text
            else:
                lines.append('    ' * depth + text)
            if kind == 'lc' or not trailing:
                brk = True
        else:
            isop = kind == 'op'
            if isop and text == '}':
                depth -= 1
            if (isop and text == '}') or brk or prev < 0:
                lines.append('    ' * depth + text)
            else:
                lines[-1] += (' ' if space(prev, k) else '') + text
            brk = False
            if isop:
                if text in '([{' and len(text) == 1:
                    br.append(text)
                elif text in (')', ']', '}'):
                    br.pop()
                if text == '{':
                    depth += 1
                    brk = True
                elif text == ';':
                    if not (br and br[-1] in '(['):
                        brk = True
                elif text == '}':
                    nx = toks[k+1] if k + 1 < m else None
                    if not (nx and nx[1] in ('else', ';', ',', ')') and nx[0] in ('kw', 'op')):
                        brk = True
        prev = k
    if lines:
        sys.stdout.write('\n'.join(lines) + '\n')

main()
```