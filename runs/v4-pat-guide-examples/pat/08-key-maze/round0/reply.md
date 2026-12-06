```pat
"""Solve key/door/teleporter mazes: shortest walk, smallest move string."""

def validate(g: list[str]) -> str:
    """Check a maze.

    g: the rows.
    returns: the validation message, or an empty string when valid.
    """
    cols = len(g[0])
    for row in g:
        if len(row) != cols:
            return "ragged rows"
    allowed = "#.SGabcdefABCDEF0123456789"
    for r in range(len(g)):
        for c in range(cols):
            if not allowed.contains(str(g[r][c])):
                return f"bad character at row {r + 1}, column {c + 1}"
    var ns = 0
    var ng = 0
    var cnt = [0 for _ in range(10)]
    for row in g:
        for ch in row:
            if ch == 'S':
                ns += 1
            elif ch == 'G':
                ng += 1
            elif ch >= '0' and ch <= '9':
                cnt[int(ch) - int('0')] += 1
    if ns != 1:
        return f"expected one S, found {ns}"
    if ng != 1:
        return f"expected one G, found {ng}"
    for d in range(10):
        if cnt[d] != 0 and cnt[d] != 2:
            return f"teleport {d} appears {cnt[d]} times"
    return ""

def solve(g: list[str]) -> str:
    """Find the best walk.

    g: a valid maze.
    returns: `no path` or `L M`.
    """
    rows = len(g)
    cols = len(g[0])
    var twin = [-1 for _ in range(rows * cols)]
    var first = [-1 for _ in range(10)]
    var start = 0
    for r in range(rows):
        for c in range(cols):
            ch = g[r][c]
            if ch == 'S':
                start = r * cols + c
            elif ch >= '0' and ch <= '9':
                d = int(ch) - int('0')
                id = r * cols + c
                if first[d] == -1:
                    first[d] = id
                else:
                    twin[id] = first[d]
                    twin[first[d]] = id
    total = rows * cols * 64
    var parent = [-2 for _ in range(total)]
    var mv = [0 for _ in range(total)]
    var queue = [start * 64]
    parent[start * 64] = -1
    var head = 0
    dr = [1, 0, 0, -1]
    dc = [0, -1, 1, 0]
    letters = "DLRU"
    while head < len(queue):
        st = queue[head]
        head += 1
        cell = st / 64
        mask = st % 64
        r = cell / cols
        c = cell % cols
        for k in range(4):
            nr = r + dr[k]
            nc = c + dc[k]
            if nr < 0 or nr >= rows or nc < 0 or nc >= cols:
                continue
            ch = g[nr][nc]
            if ch == '#':
                continue
            if ch >= 'A' and ch <= 'F':
                bit = int(ch) - int('A')
                if (mask >> bit) & 1 == 0:
                    continue
            var nmask = mask
            if ch >= 'a' and ch <= 'f':
                nmask = mask | (1 << (int(ch) - int('a')))
            var ncell = nr * cols + nc
            if ch >= '0' and ch <= '9':
                ncell = twin[ncell]
            if ch == 'G':
                var out = str(letters[k])
                var steps = 1
                var cur = st
                while parent[cur] != -1:
                    out = str(letters[mv[cur]]) + out
                    steps += 1
                    cur = parent[cur]
                return f"{steps} {out}"
            nst = ncell * 64 + nmask
            if parent[nst] == -2:
                parent[nst] = st
                mv[nst] = k
                queue.append(nst)
    return "no path"

def main() throws IoError:
    """Read mazes from stdin and print one line per maze.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var cur: list[str] = []
    var n = 0
    var failed = false
    var all_lines: list[str] = lines.clone()
    all_lines.append("")
    for line in all_lines:
        if line == "":
            if len(cur) > 0:
                n += 1
                msg = validate(cur)
                if msg != "":
                    failed = true
                    print(f"maze {n}: {msg}")
                else:
                    res = solve(cur)
                    print(f"maze {n}: {res}")
                cur.clear()
        else:
            cur.append(line)
    if failed:
        exit(1)
```