```python
import sys
from collections import deque

def solve(g):
    H = len(g)
    W = len(g[0])
    tp = {}
    for r in range(H):
        for c in range(W):
            ch = g[r][c]
            if ch.isdigit():
                tp.setdefault(ch, []).append((r, c))
            if ch == 'S':
                s = (r, c)
    start = (s[0] * W + s[1]) * 64
    par = {start: None}
    dq = deque([start])
    moves = [('D', 1, 0), ('L', 0, -1), ('R', 0, 1), ('U', -1, 0)]
    while dq:
        st = dq.popleft()
        mask = st % 64
        pos = st // 64
        r, c = divmod(pos, W)
        for m, dr, dc in moves:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < H and 0 <= nc < W):
                continue
            ch = g[nr][nc]
            if ch == '#':
                continue
            nm = mask
            if 'A' <= ch <= 'F':
                if not (mask >> (ord(ch) - 65)) & 1:
                    continue
            elif 'a' <= ch <= 'f':
                nm = mask | (1 << (ord(ch) - 97))
            elif ch.isdigit():
                a, b = tp[ch]
                (nr, nc) = b if (nr, nc) == a else a
            ns = (nr * W + nc) * 64 + nm
            if ns in par:
                continue
            par[ns] = (st, m)
            if ch == 'G':
                path = []
                cur = ns
                while par[cur] is not None:
                    cur, mv = par[cur]
                    path.append(mv)
                path.reverse()
                return "%d %s" % (len(path), "".join(path))
            dq.append(ns)
    return "no path"

def validate(g):
    W = len(g[0])
    if any(len(x) != W for x in g):
        return "ragged rows"
    allowed = set("#.SG" + "abcdef" + "ABCDEF" + "0123456789")
    for r, row in enumerate(g):
        for c, ch in enumerate(row):
            if ch not in allowed:
                return "bad character at row %d, column %d" % (r + 1, c + 1)
    txt = "".join(g)
    k = txt.count('S')
    if k != 1:
        return "expected one S, found %d" % k
    k = txt.count('G')
    if k != 1:
        return "expected one G, found %d" % k
    for d in "0123456789":
        k = txt.count(d)
        if k not in (0, 2):
            return "teleport %s appears %d times" % (d, k)
    return None

def main():
    lines = sys.stdin.read().split("\n")
    mazes = []
    cur = []
    for l in lines:
        if l == "":
            if cur:
                mazes.append(cur)
                cur = []
        else:
            cur.append(l)
    if cur:
        mazes.append(cur)
    out = []
    fail = False
    for i, g in enumerate(mazes, 1):
        v = validate(g)
        if v is not None:
            fail = True
            out.append("maze %d: %s" % (i, v))
        else:
            out.append("maze %d: %s" % (i, solve(g)))
    if out:
        sys.stdout.write("\n".join(out) + "\n")
    sys.exit(1 if fail else 0)

main()
```