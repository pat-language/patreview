import sys
from collections import deque

ALLOWED = set("#.SGabcdefABCDEF0123456789")
MOVES = [("D", 1, 0), ("L", 0, -1), ("R", 0, 1), ("U", -1, 0)]


class Invalid(Exception):
    pass


def validate(rows):
    if any(len(r) != len(rows[0]) for r in rows):
        raise Invalid("ragged rows")
    for i, row in enumerate(rows, 1):
        for j, ch in enumerate(row, 1):
            if ch not in ALLOWED:
                raise Invalid(f"bad character at row {i}, column {j}")
    for mark in "SG":
        n = sum(r.count(mark) for r in rows)
        if n != 1:
            raise Invalid(f"expected one {mark}, found {n}")
    for d in "0123456789":
        n = sum(r.count(d) for r in rows)
        if n not in (0, 2):
            raise Invalid(f"teleport {d} appears {n} times")


def solve(rows):
    """Breadth-first search over (cell, keys held); returns the move string or None."""
    h, w = len(rows), len(rows[0])
    cells = "".join(rows)
    start = cells.index("S")
    partner = {}
    for d in "0123456789":
        at = [k for k, ch in enumerate(cells) if ch == d]
        if at:
            partner[at[0]], partner[at[1]] = at[1], at[0]
    # Successor cell for each (cell, move), None when off the grid or a wall.
    succ = []
    for k in range(h * w):
        r, c = divmod(k, w)
        out = []
        for name, dr, dc in MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and cells[nr * w + nc] != "#":
                t = nr * w + nc
                out.append((name, partner.get(t, t)))
        succ.append(out)
    first = (start, 0)
    parent = {first: None}
    queue = deque([first])
    while queue:
        state = queue.popleft()
        pos, keys = state
        for name, t in succ[pos]:
            ch = cells[t]
            nkeys = keys
            if "A" <= ch <= "F" and not keys >> (ord(ch) - ord("A")) & 1:
                continue
            if "a" <= ch <= "f":
                nkeys = keys | 1 << (ord(ch) - ord("a"))
            nxt = (t, nkeys)
            if nxt in parent:
                continue
            parent[nxt] = (state, name)
            if ch == "G":
                path = []
                while parent[nxt] is not None:
                    nxt, step = parent[nxt]
                    path.append(step)
                return "".join(reversed(path))
            queue.append(nxt)
    return None


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    mazes, cur = [], []
    for line in lines + [""]:
        if line:
            cur.append(line)
        elif cur:
            mazes.append(cur)
            cur = []
    out = []
    failed = False
    for no, rows in enumerate(mazes, 1):
        try:
            validate(rows)
        except Invalid as e:
            out.append(f"maze {no}: {e}")
            failed = True
            continue
        path = solve(rows)
        out.append(f"maze {no}: no path" if path is None else f"maze {no}: {len(path)} {path}")
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(1 if failed else 0)


main()
