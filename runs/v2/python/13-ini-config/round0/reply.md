```python
import sys
import re

def main():
    data = sys.stdin.buffer.read().decode('latin-1')
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    hdr = re.compile(r'\[[A-Za-z0-9_.]+\]')
    keyre = re.compile(r'[A-Za-z0-9_]+')
    sections = {}
    cur = None
    out = []
    errors = 0
    for i, line in enumerate(lines, 1):
        t = line.strip(' \t')
        if t == '' or t[0] in ';#':
            continue
        if t[0] == '[':
            if hdr.fullmatch(t):
                cur = t[1:-1]
                sections.setdefault(cur, {})
            else:
                out.append("line %d: syntax error" % i)
                errors += 1
            continue
        if '=' not in t:
            out.append("line %d: syntax error" % i)
            errors += 1
            continue
        k, v = t.split('=', 1)
        k = k.strip(' \t')
        v = v.strip(' \t')
        if not keyre.fullmatch(k):
            out.append("line %d: syntax error" % i)
            errors += 1
            continue
        if cur is None:
            out.append("line %d: key outside section" % i)
            errors += 1
            continue
        if k in sections[cur]:
            out.append("line %d: duplicate key %s" % (i, k))
            errors += 1
            continue
        if k.endswith('_port'):
            ok = False
            if v and all(c in '0123456789' for c in v):
                s = v.lstrip('0')
                if s and len(s) <= 5 and 1 <= int(s) <= 65535:
                    ok = True
            if not ok:
                out.append("line %d: invalid port value '%s'" % (i, v))
                errors += 1
                continue
        if k.endswith('_enabled'):
            if v not in ('true', 'false'):
                out.append("line %d: invalid boolean '%s'" % (i, v))
                errors += 1
                continue
        sections[cur][k] = v
    for name in sorted(sections):
        out.append("[%s]" % name)
        for k in sorted(sections[name]):
            out.append("%s=%s" % (k, sections[name][k]))
    sys.stdout.write(''.join(l + '\n' for l in out))
    sys.exit(2 if errors else 0)

main()
```