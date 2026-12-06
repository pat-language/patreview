```python
import sys, re, heapq

NUM = re.compile(r'^(0|[1-9][0-9]{0,8})$')
HEX = re.compile(r'^(-|[0-9a-f]+)$')


def canon(items):
    items = sorted(items, key=lambda x: (x[1], x[0]))
    res = []
    code = 0
    prev = 0
    for i, (s, l) in enumerate(items):
        if i == 0:
            code = 0
        else:
            code = (code + 1) << (l - prev)
        prev = l
        res.append((s, l, code))
    return res


def esc(bs):
    out = []
    for b in bs:
        if b == 92:
            out.append('\\\\')
        elif b == 34:
            out.append('\\"')
        elif b == 10:
            out.append('\\n')
        else:
            out.append(chr(b))
    return ''.join(out)


def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    n = len(lines)
    out = []
    i = 0
    failed = False
    malformed = None
    while i < n:
        ln = lines[i]
        if ln == 'DECODE':
            j = i + 1
            if j >= n:
                malformed = n + 1
                break
            p = lines[j].split(' ')
            if len(p) != 2 or p[0] != 'symbols' or not NUM.match(p[1]):
                malformed = j + 1
                break
            K = int(p[1])
            j += 1
            syms = []
            bad = None
            for _ in range(K):
                if j >= n:
                    bad = n + 1
                    break
                p = lines[j].split(' ')
                ok = False
                if len(p) == 2 and NUM.match(p[0]) and NUM.match(p[1]):
                    s = int(p[0])
                    l = int(p[1])
                    if (s == 10 or 32 <= s <= 126) and 1 <= l <= 32:
                        ok = True
                if not ok:
                    bad = j + 1
                    break
                syms.append((s, l))
                j += 1
            if bad:
                malformed = bad
                break
            if j >= n:
                malformed = n + 1
                break
            p = lines[j].split(' ')
            if len(p) != 2 or p[0] != 'bits' or not NUM.match(p[1]):
                malformed = j + 1
                break
            N = int(p[1])
            j += 1
            if j >= n:
                malformed = n + 1
                break
            p = lines[j].split(' ')
            if len(p) != 2 or p[0] != 'data' or not HEX.match(p[1]):
                malformed = j + 1
                break
            H = p[1]
            j += 1
            i = j
            # checks
            err = None
            seen = set()
            for s, l in syms:
                if s in seen:
                    err = 'duplicate symbol %d' % s
                    break
                seen.add(s)
            if err is None:
                if sum(1 << (32 - l) for s, l in syms) > (1 << 32):
                    err = 'oversubscribed code'
            if err is None:
                hd = '' if H == '-' else H
                if len(hd) != (N + 3) // 4:
                    err = 'bit count mismatch'
            if err is None:
                bits = ''.join(format(int(c, 16), '04b') for c in hd)
                if '1' in bits[N:]:
                    err = 'nonzero padding'
            if err is None:
                table = canon(syms)
                codes = {}
                prefixes = set()
                for s, l, c in table:
                    codes[(l, c)] = s
                    for k in range(l):
                        prefixes.add((k, c >> (l - k)))
                res = []
                v = 0
                l = 0
                for pos in range(N):
                    v = (v << 1) | (bits[pos] == '1')
                    l += 1
                    if (l, v) in codes:
                        res.append(codes[(l, v)])
                        v = 0
                        l = 0
                    elif (l, v) not in prefixes:
                        err = 'invalid code at bit %d' % pos
                        break
                if err is None and l > 0:
                    err = 'truncated code'
            if err is not None:
                failed = True
                out.append('error: ' + err)
            else:
                out.append('text "%s"' % esc(res))
        else:
            p = ln.split(' ')
            if len(p) != 2 or p[0] != 'ENCODE' or not NUM.match(p[1]):
                malformed = i + 1
                break
            K = int(p[1])
            if i + 1 + K > n:
                malformed = n + 1
                break
            text = ''.join(lines[i + 1 + t] + '\n' for t in range(K))
            i = i + 1 + K
            bs = text.encode('latin-1')
            cnt = {}
            for b in bs:
                cnt[b] = cnt.get(b, 0) + 1
            lens = {}
            if len(cnt) == 1:
                for s in cnt:
                    lens[s] = 1
            elif len(cnt) > 1:
                heap = [(w, s, s) for s, w in cnt.items()]
                heapq.heapify(heap)
                children = {}
                c = 0
                while len(heap) > 1:
                    a = heapq.heappop(heap)
                    b = heapq.heappop(heap)
                    order = 256 + c
                    c += 1
                    children[order] = (a[1], b[1])
                    heapq.heappush(heap, (a[0] + b[0], order, order))
                root = heap[0][1]
                stack = [(root, 0)]
                while stack:
                    node, d = stack.pop()
                    if node in children:
                        for ch in children[node]:
                            stack.append((ch, d + 1))
                    else:
                        lens[node] = d
            table = canon(list(lens.items()))
            cm = {}
            out.append('symbols %d' % len(table))
            for s, l, cd in table:
                cs = format(cd, 'b').zfill(l)
                cm[s] = cs
                out.append('%d %d %s' % (s, l, cs))
            stream = ''.join(cm[b] for b in bs)
            N = len(stream)
            out.append('bits %d' % N)
            if N == 0:
                out.append('data -')
            else:
                pad = stream + '0' * (-N % 4)
                out.append('data ' + ''.join(
                    '%x' % int(pad[k:k + 4], 2) for k in range(0, len(pad), 4)))
    if malformed is not None:
        out.append('error: malformed line %d' % malformed)
    if out:
        sys.stdout.write('\n'.join(out) + '\n')
    sys.exit(2 if malformed is not None else (1 if failed else 0))


main()
```