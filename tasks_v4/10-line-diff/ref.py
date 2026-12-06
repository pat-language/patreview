import re
import sys

HEADER = re.compile(r"([0-9]+) ([0-9]+) ([0-9]) (exact|squash)")


def edit_script(a, b):
    """The lexicographically smallest minimal script, with keep < delete < insert.

    a and b are the lines' comparison keys."""
    n, m = len(a), len(b)
    # cost[i][j]: fewest deletions + insertions turning a[i:] into b[j:]
    cost = [[0] * (m + 1) for _ in range(n + 1)]
    for j in range(m + 1):
        cost[n][j] = m - j
    for i in range(n - 1, -1, -1):
        row, below = cost[i], cost[i + 1]
        row[m] = n - i
        ai = a[i]
        for j in range(m - 1, -1, -1):
            if ai == b[j]:
                row[j] = below[j + 1]
            else:
                d, ins = below[j], row[j + 1]
                row[j] = (d if d < ins else ins) + 1
    ops = []
    i = j = 0
    while i < n or j < m:
        if i < n and j < m and a[i] == b[j]:
            ops.append(("K", i, j))
            i += 1
            j += 1
        elif i < n and cost[i][j] == cost[i + 1][j] + 1:
            ops.append(("D", i, j))
            i += 1
        else:
            ops.append(("I", i, j))
            j += 1
    return ops


def hunk_ranges(ops, ctx):
    """Index ranges [lo, hi) of ops forming the hunks."""
    changes = [k for k, op in enumerate(ops) if op[0] != "K"]
    groups = []
    for k in changes:
        if groups and k - groups[-1][1] - 1 <= 2 * ctx:
            groups[-1][1] = k
        else:
            groups.append([k, k])
    return [(max(0, lo - ctx), min(len(ops), hi + 1 + ctx)) for lo, hi in groups]


def span(start, length):
    """start is the 0-based index of the first line; GNU convention for empty ranges."""
    if length == 1:
        return str(start + 1)
    if length == 0:
        return f"{start},0"
    return f"{start + 1},{length}"


def squash(line):
    return re.sub(" +", " ", line)


def diff(a, b, ctx, mode, out):
    """Append the case's output lines; return True if the files differ."""
    key = squash if mode == "squash" else (lambda line: line)
    ops = edit_script([key(x) for x in a], [key(y) for y in b])
    for lo, hi in hunk_ranges(ops, ctx):
        part = ops[lo:hi]
        alen = sum(1 for op in part if op[0] != "I")
        blen = sum(1 for op in part if op[0] != "D")
        out.append(f"@@ -{span(part[0][1], alen)} +{span(part[0][2], blen)} @@")
        for kind, i, j in part:
            if kind == "K":
                out.append(" " + a[i])
            elif kind == "D":
                out.append("-" + a[i])
            else:
                out.append("+" + b[j])
    dels = sum(1 for op in ops if op[0] == "D")
    ins = sum(1 for op in ops if op[0] == "I")
    out.append(f"{dels} deleted, {ins} inserted, {len(ops) - dels - ins} kept")
    return dels + ins > 0


def main():
    lines = sys.stdin.read().split("\n")
    if lines[-1] == "":
        lines.pop()
    out = []
    code = 0
    pos = 0
    while pos < len(lines):
        m = HEADER.fullmatch(lines[pos])
        if not m:
            out.append(f"error: line {pos + 1}: bad header")
            code = 2
            break
        n, k, ctx = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if pos + 1 + n + k > len(lines):
            out.append(f"error: line {len(lines) + 1}: unexpected end of input")
            code = 2
            break
        a = lines[pos + 1:pos + 1 + n]
        b = lines[pos + 1 + n:pos + 1 + n + k]
        if diff(a, b, ctx, m.group(4), out):
            code = 1
        pos += 1 + n + k
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(code)


main()
