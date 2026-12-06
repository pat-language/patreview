```pat
"""Minimal line diff in unified format."""

def parse_num(s: str) -> int:
    """Parse a non-empty digit string, capped.

    s: the text.
    returns: the value, or -1 when invalid.
    """
    if len(s) == 0:
        return -1
    var v = 0
    for ch in s:
        if ch < '0' or ch > '9':
            return -1
        v = v * 10 + (int(ch) - 48)
        if v > 1000000000:
            v = 1000000000
    return v

def parse_header(line: str) -> list[int]:
    """Parse a header line.

    line: the text.
    returns: [n, m, c, mode] or an empty list when invalid.
    """
    parts = line.split(" ")
    var bad: list[int] = []
    if len(parts) != 4:
        return bad
    n = parse_num(parts[0])
    m = parse_num(parts[1])
    if n < 0 or m < 0:
        return bad
    if len(parts[2]) != 1:
        return bad
    c = parse_num(parts[2])
    if c < 0:
        return bad
    var mode = 0
    if parts[3] == "exact":
        mode = 0
    elif parts[3] == "squash":
        mode = 1
    else:
        return bad
    return [n, m, c, mode]

def norm(s: str) -> str:
    """Collapse runs of spaces into one space.

    s: the text.
    returns: the squashed text.
    """
    var out = ""
    var prev = false
    for ch in s:
        if ch == ' ':
            if not prev:
                out += " "
            prev = true
        else:
            out += ch
            prev = false
    return out

def fmt_range(first: int, cnt: int, before: int) -> str:
    """Format a hunk range.

    first: number of the first covered line.
    cnt: how many lines are covered.
    before: lines before the position.
    returns: the range text.
    """
    if cnt == 0:
        return f"{before},0"
    if cnt == 1:
        return f"{first}"
    return f"{first},{cnt}"

def main() throws IoError:
    """Read cases from stdin and print diffs."""
    lines = open("/dev/stdin", "r")?.lines()?
    total = len(lines)
    var pos = 0
    var changed = false
    while pos < total:
        h = parse_header(lines[pos])
        if len(h) == 0:
            print(f"error: line {pos + 1}: bad header")
            exit(2)
        n = h[0]
        m = h[1]
        c = h[2]
        mode = h[3]
        if pos + n + m >= total + 1 or pos + 1 + n + m > total:
            print(f"error: line {total + 1}: unexpected end of input")
            exit(2)
        var a: list[str] = []
        var b: list[str] = []
        var ka: list[str] = []
        var kb: list[str] = []
        for k in range(n):
            t = lines[pos + 1 + k]
            a.append(t)
            if mode == 1:
                ka.append(norm(t))
            else:
                ka.append(t)
        for k in range(m):
            t = lines[pos + 1 + n + k]
            b.append(t)
            if mode == 1:
                kb.append(norm(t))
            else:
                kb.append(t)
        pos = pos + 1 + n + m
        w = m + 1
        var dp = [0 for _ in range((n + 1) * w)]
        var i = n
        while i >= 0:
            var j = m
            while j >= 0:
                if i == n:
                    dp[i * w + j] = m - j
                elif j == m:
                    dp[i * w + j] = n - i
                else:
                    var best = min(dp[(i + 1) * w + j], dp[i * w + j + 1]) + 1
                    if ka[i] == kb[j]:
                        best = min(best, dp[(i + 1) * w + j + 1])
                    dp[i * w + j] = best
                j -= 1
            i -= 1
        var ops: list[int] = []
        var ai: list[int] = []
        var bi: list[int] = []
        var x = 0
        var y = 0
        var dels = 0
        var ins = 0
        var keeps = 0
        while x < n or y < m:
            ai.append(x)
            bi.append(y)
            cur = dp[x * w + y]
            if x < n and y < m and ka[x] == kb[y] and dp[(x + 1) * w + y + 1] == cur:
                ops.append(0)
                x += 1
                y += 1
                keeps += 1
            elif x < n and dp[(x + 1) * w + y] + 1 == cur:
                ops.append(1)
                x += 1
                dels += 1
            else:
                ops.append(2)
                y += 1
                ins += 1
        var ch: list[int] = []
        for k in range(len(ops)):
            if ops[k] != 0:
                ch.append(k)
        var g = 0
        while g < len(ch):
            var e = g
            while e + 1 < len(ch) and ch[e + 1] - ch[e] - 1 <= 2 * c:
                e += 1
            start = max(ch[g] - c, 0)
            stop = min(ch[e] + c, len(ops) - 1)
            var la = 0
            var lb = 0
            for k in range(start, stop + 1):
                if ops[k] != 2:
                    la += 1
                if ops[k] != 1:
                    lb += 1
            ra = fmt_range(ai[start] + 1, la, ai[start])
            rb = fmt_range(bi[start] + 1, lb, bi[start])
            print(f"@@ -{ra} +{rb} @@")
            for k in range(start, stop + 1):
                if ops[k] == 0:
                    print(" " + a[ai[k]])
                elif ops[k] == 1:
                    print("-" + a[ai[k]])
                else:
                    print("+" + b[bi[k]])
            g = e + 1
        print(f"{dels} deleted, {ins} inserted, {keeps} kept")
        if dels + ins > 0:
            changed = true
    if changed:
        exit(1)
```