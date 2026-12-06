```python
import sys, re

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    total = len(lines)
    out = []
    pos = 0
    changed = False
    err = False
    hre = re.compile(r'([0-9]+) ([0-9]+) ([0-9]) (exact|squash)')
    while pos < total:
        mt = hre.fullmatch(lines[pos])
        if not mt:
            out.append("error: line %d: bad header" % (pos + 1))
            err = True
            break
        n = int(mt.group(1)); m = int(mt.group(2)); c = int(mt.group(3)); mode = mt.group(4)
        if pos + 1 + n + m > total:
            out.append("error: line %d: unexpected end of input" % (total + 1))
            err = True
            break
        A = lines[pos + 1:pos + 1 + n]
        B = lines[pos + 1 + n:pos + 1 + n + m]
        pos += 1 + n + m
        if mode == 'squash':
            KA = [re.sub(' +', ' ', s) for s in A]
            KB = [re.sub(' +', ' ', s) for s in B]
        else:
            KA = A; KB = B
        L = [[0] * (m + 1) for _ in range(n + 1)]
        for i in range(n - 1, -1, -1):
            Li = L[i]; Ln = L[i + 1]; ka = KA[i]
            for j in range(m - 1, -1, -1):
                if ka == KB[j]:
                    Li[j] = Ln[j + 1] + 1
                else:
                    a = Ln[j]; b = Li[j + 1]
                    Li[j] = a if a > b else b
        ops = []
        i = j = 0
        while i < n or j < m:
            if i < n and j < m and KA[i] == KB[j] and L[i][j] == L[i + 1][j + 1] + 1:
                ops.append(('k', i, j)); i += 1; j += 1
            elif i < n and L[i + 1][j] == L[i][j]:
                ops.append(('d', i, j)); i += 1
            else:
                ops.append(('i', i, j)); j += 1
        D = sum(1 for o in ops if o[0] == 'd')
        I = sum(1 for o in ops if o[0] == 'i')
        K = len(ops) - D - I
        if D or I:
            changed = True
        idx = [k for k, o in enumerate(ops) if o[0] != 'k']
        groups = []
        for k in idx:
            if groups and k - groups[-1][1] - 1 <= 2 * c:
                groups[-1][1] = k
            else:
                groups.append([k, k])
        def fmt(first, ln, p):
            if ln == 0:
                return "%d,0" % p
            if ln == 1:
                return "%d" % first
            return "%d,%d" % (first, ln)
        for f, l in groups:
            s = max(0, f - c)
            e = min(len(ops), l + c + 1)
            sub = ops[s:e]
            la = sum(1 for o in sub if o[0] != 'i')
            lb = sum(1 for o in sub if o[0] != 'd')
            ai = ops[s][1]; bi = ops[s][2]
            out.append("@@ -%s +%s @@" % (fmt(ai + 1, la, ai), fmt(bi + 1, lb, bi)))
            for t, x, y in sub:
                if t == 'k':
                    out.append(' ' + A[x])
                elif t == 'd':
                    out.append('-' + A[x])
                else:
                    out.append('+' + B[y])
        out.append("%d deleted, %d inserted, %d kept" % (D, I, K))
    if out:
        sys.stdout.write('\n'.join(out) + '\n')
    sys.exit(2 if err else (1 if changed else 0))

main()
```