```pat
"""Maze with keys, doors and teleporters: BFS over (cell, key set)."""

def validate(g: list[str]) -> str:
    """Check a maze.

    g: the rows.
    returns: the failure message, or an empty string if valid.
    """
    h = len(g)
    w = len(g[0])
    for r in range(h):
        if len(g[r]) != w:
            return "ragged rows"
    for r in range(h):
        for c in range(w):
            ch = g[r][c]
            var ok = ch == '#' or ch == '.' or ch == 'S' or ch == 'G'
            if (ch >= 'a' and ch <= 'f') or (ch >= 'A' and ch <= 'F') or (ch >= '0' and ch <= '9'):
                ok = true
            if not ok:
                return f"bad character at row {r + 1}, column {c + 1}"
    var ns = 0
    var ng = 0
    var digs = [0 for _ in range(10)]
    for r in range(h):
        for c in range(w):
            ch = g[r][c]
            if ch == 'S':
                ns += 1
            if ch == 'G':
                ng += 1
            if ch >= '0' and ch <= '9':
                digs[int(ch) - int('0')] += 1
    if ns != 1:
        return f"expected one S, found {ns}"
    if ng != 1:
        return f"expected one G, found {ng}"
    for d in range(10):
        if digs[d] != 0 and digs[d] != 2:
            return f"teleport {d} appears {digs[d]} times"
    return ""

def solve(g: list[str]) -> str:
    """Find the smallest shortest walk in a valid maze.

    g: the rows.
    returns: the result text.
    """
    h = len(g)
    w = len(g[0])
    var twin = [-1 for _ in range(h * w)]
    var first = [-1 for _ in range(10)]
    var start = 0
    for r in range(h):
        for c in range(w):
            ch = g[r][c]
            if ch == 'S':
                start = r * w + c
            if ch >= '0' and ch <= '9':
                d = int(ch) - int('0')
                if first[d] < 0:
                    first[d] = r * w + c
                else:
                    twin[r * w + c] = first[d]
                    twin[first[d]] = r * w + c
    total = h * w * 64
    var seen = [false for _ in range(total)]
    var par = [-1 for _ in range(total)]
    var mv = [0 for _ in range(total)]
    var queue: list[int] = []
    s0 = start * 64
    seen[s0] = true
    queue.append(s0)
    var head = 0
    dr = [1, 0, 0, -1]
    dc = [0, -1, 1, 0]
    names = ["D", "L", "R", "U"]
    while head < len(queue):
        cur = queue[head]
        head += 1
        cell = cur / 64
        mask = cur % 64
        r = cell / w
        c = cell % w
        for d in range(4):
            nr = r + dr[d]
            nc = c + dc[d]
            if nr < 0 or nr >= h or nc < 0 or nc >= w:
                continue
            ch = g[nr][nc]
            if ch == '#':
                continue
            var nm = mask
            var pos = nr * w + nc
            if ch >= 'A' and ch <= 'F':
                bit = int(ch) - int('A')
                if ((mask >> bit) & 1) == 0:
                    continue
            if ch >= 'a' and ch <= 'f':
                bit = int(ch) - int('a')
                nm = mask | (1 << bit)
            if ch >= '0' and ch <= '9':
                pos = twin[pos]
            if ch == 'G':
                var letters: list[str] = [names[d]]
                var s = cur
                while s != s0:
                    letters.append(names[mv[s]])
                    s = par[s]
                var out = ""
                for i in range(len(letters) - 1, -1, -1):
                    out += letters[i]
                return f"{len(letters)} {out}"
            ns = pos * 64 + nm
            if not seen[ns]:
                seen[ns] = true
                par[ns] = cur
                mv[ns] = d
                queue.append(ns)
    return "no path"

def main() throws IoError:
    """Read all mazes from stdin and print one line per maze.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    parts = text.split("\n")
    var mazes: list[list[str]] = []
    var curm: list[str] = []
    for p in parts:
        if p == "":
            if len(curm) > 0:
                mazes.append(curm.clone())
                curm = []
        else:
            curm.append(p)
    if len(curm) > 0:
        mazes.append(curm.clone())
    var failed = false
    for i, g in enumerate(mazes, 1):
        msg = validate(g)
        if msg != "":
            failed = true
            print(f"maze {i}: {msg}")
        else:
            res = solve(g)
            print(f"maze {i}: {res}")
    if failed:
        exit(1)
```