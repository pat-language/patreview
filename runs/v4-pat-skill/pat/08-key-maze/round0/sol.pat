"""Maze with keys, doors and teleporters: lexicographically smallest shortest walk."""

def validate(rows: list[str]) -> str:
    """Check a maze.

    rows: the maze rows.
    returns: the error message, or an empty string when valid.
    """
    w = len(rows[0])
    for r in rows:
        if len(r) != w:
            return "ragged rows"
    for i, r in enumerate(rows, 1):
        for j, c in enumerate(r, 1):
            ok = c == '#' or c == '.' or c == 'S' or c == 'G' or (c >= 'a' and c <= 'f') or (c >= 'A' and c <= 'F') or (c >= '0' and c <= '9')
            if not ok:
                return f"bad character at row {i}, column {j}"
    var ns = 0
    var ng = 0
    var digits = [0 for _ in range(10)]
    for r in rows:
        for c in r:
            if c == 'S':
                ns += 1
            if c == 'G':
                ng += 1
            if c >= '0' and c <= '9':
                digits[int(c) - 48] += 1
    if ns != 1:
        return f"expected one S, found {ns}"
    if ng != 1:
        return f"expected one G, found {ng}"
    for d in range(10):
        if digits[d] != 0 and digits[d] != 2:
            return f"teleport {d} appears {digits[d]} times"
    return ""

def solve(rows: list[str]) -> str:
    """Find the best walk of a valid maze.

    rows: the maze rows.
    returns: the output text after the maze label.
    """
    h = len(rows)
    w = len(rows[0])
    var cells: list[char] = []
    for r in rows:
        for c in r:
            cells.append(c)
    var tp = [-1 for _ in range(h * w)]
    var first = [-1 for _ in range(10)]
    var start = 0
    for i in range(h * w):
        c = cells[i]
        if c == 'S':
            start = i
        if c >= '0' and c <= '9':
            d = int(c) - 48
            if first[d] < 0:
                first[d] = i
            else:
                tp[i] = first[d]
                tp[first[d]] = i
    n = h * w * 64
    var par = [-2 for _ in range(n)]
    var mv = [0 for _ in range(n)]
    var queue: list[int] = [start * 64]
    par[start * 64] = -1
    letters = "DLRU"
    dr = [1, 0, 0, -1]
    dc = [0, -1, 1, 0]
    var head = 0
    while head < len(queue):
        st = queue[head]
        head += 1
        pos = st / 64
        mask = st % 64
        r = pos / w
        c = pos % w
        for k in range(4):
            nr = r + dr[k]
            nc = c + dc[k]
            if nr < 0 or nr >= h or nc < 0 or nc >= w:
                continue
            var np = nr * w + nc
            ch = cells[np]
            var nm = mask
            if ch == '#':
                continue
            if ch >= 'A' and ch <= 'F':
                if (mask >> (int(ch) - 65)) & 1 == 0:
                    continue
            if ch >= 'a' and ch <= 'f':
                nm = mask | (1 << (int(ch) - 97))
            if ch >= '0' and ch <= '9':
                np = tp[np]
            ns = np * 64 + nm
            if par[ns] != -2:
                continue
            par[ns] = st
            mv[ns] = k
            if ch == 'G':
                var out: list[str] = []
                var cur = ns
                while par[cur] != -1:
                    out.append(letters[mv[cur]:mv[cur] + 1])
                    cur = par[cur]
                var s = ""
                for i in range(len(out) - 1, -1, -1):
                    s += out[i]
                return f"{len(s)} {s}"
            queue.append(ns)
    return "no path"

def main() throws IoError:
    """Read mazes from stdin and print one line per maze.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var groups: list[list[str]] = []
    var cur: list[str] = []
    for line in lines:
        if line == "":
            if len(cur) > 0:
                groups.append(move cur)
                cur = []
        else:
            cur.append(line)
    if len(cur) > 0:
        groups.append(move cur)
    var failed = false
    for i, g in enumerate(groups, 1):
        msg = validate(g)
        if msg != "":
            failed = true
            print(f"maze {i}: {msg}")
        else:
            print(f"maze {i}: {solve(g)}")
    if failed:
        exit(1)
