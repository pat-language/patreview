```pat
"""Minimal line diff in unified format."""


def squash(s: str) -> str:
    """Collapse every maximal run of spaces into a single space.

    s: the line.
    returns: the squashed line.
    """
    var out = ""
    var prev = false
    for ch in s:
        if ch == ' ':
            if not prev:
                out = out + " "
            prev = true
        else:
            out = out + str(ch)
            prev = false
    return out


def is_digits(p: str) -> bool:
    """Tell whether a string is one or more decimal digits.

    p: the text.
    returns: true when it is non-empty and all digits.
    """
    if len(p) == 0:
        return false
    for ch in p:
        if ch < '0' or ch > '9':
            return false
    return true


def parse_header(s: str) -> Option[list[int]]:
    """Parse a case header.

    s: the line.
    returns: [n, m, c, squash flag], or None when it is not a header.
    """
    parts = s.split(" ")
    if len(parts) != 4:
        return None
    if not is_digits(parts[0]) or not is_digits(parts[1]):
        return None
    if len(parts[2]) != 1 or not is_digits(parts[2]):
        return None
    var mode = 0
    if parts[3] == "exact":
        mode = 0
    elif parts[3] == "squash":
        mode = 1
    else:
        return None
    n = parts[0].parse_int().unwrap_or(1000000000000)
    m = parts[1].parse_int().unwrap_or(1000000000000)
    c = parts[2].parse_int().unwrap_or(0)
    return Some([n, m, c, mode])


def rng(start0: int, l: int) -> str:
    """Format a hunk range.

    start0: the number of lines before the range.
    l: the number of lines covered.
    returns: the range text.
    """
    if l == 0:
        return f"{start0},0"
    if l == 1:
        return f"{start0 + 1}"
    return f"{start0 + 1},{l}"


def diff(a: list[str], b: list[str], ka: list[str], kb: list[str], c: int) -> bool:
    """Print the hunks and summary of the minimal edit script.

    a: file A lines.
    b: file B lines.
    ka: comparison keys of A.
    kb: comparison keys of B.
    c: the context size.
    returns: true when the script has a change.
    """
    n = len(a)
    m = len(b)
    w = m + 1
    var dp: list[int] = []
    for q in range((n + 1) * w):
        dp.append(0)
    for i in range(n, -1, -1):
        for j in range(m, -1, -1):
            var v = 0
            if i == n:
                v = m - j
            elif j == m:
                v = n - i
            else:
                v = min(dp[(i + 1) * w + j], dp[i * w + j + 1]) + 1
                if ka[i] == kb[j]:
                    v = min(v, dp[(i + 1) * w + j + 1])
            dp[i * w + j] = v
    var opk: list[int] = []
    var opa: list[int] = []
    var opb: list[int] = []
    var i = 0
    var j = 0
    var nd = 0
    var ni = 0
    var nk = 0
    while i < n or j < m:
        cur = dp[i * w + j]
        opa.append(i)
        opb.append(j)
        if i < n and j < m and ka[i] == kb[j] and dp[(i + 1) * w + j + 1] == cur:
            opk.append(0)
            nk += 1
            i += 1
            j += 1
        elif i < n and dp[(i + 1) * w + j] + 1 == cur:
            opk.append(1)
            nd += 1
            i += 1
        else:
            opk.append(2)
            ni += 1
            j += 1
    total = len(opk)
    var ch: list[int] = []
    for t in range(total):
        if opk[t] != 0:
            ch.append(t)
    var idx = 0
    while idx < len(ch):
        s = ch[idx]
        var last = s
        idx += 1
        while idx < len(ch) and ch[idx] - last - 1 <= 2 * c:
            last = ch[idx]
            idx += 1
        lo = max(0, s - c)
        hi = min(total - 1, last + c)
        var la = 0
        var lb = 0
        for t in range(lo, hi + 1):
            if opk[t] != 2:
                la += 1
            if opk[t] != 1:
                lb += 1
        print(f"@@ -{rng(opa[lo], la)} +{rng(opb[lo], lb)} @@")
        for t in range(lo, hi + 1):
            if opk[t] == 0:
                print(" " + a[opa[t]])
            elif opk[t] == 1:
                print("-" + a[opa[t]])
            else:
                print("+" + b[opb[t]])
    print(f"{nd} deleted, {ni} inserted, {nk} kept")
    return nd + ni > 0


def process(lines: list[str]) -> int:
    """Run all cases of the input.

    lines: the input lines.
    returns: the exit code.
    """
    var pos = 0
    total = len(lines)
    var changed = false
    while pos < total:
        hv = parse_header(lines[pos])
        if hv.is_none():
            print(f"error: line {pos + 1}: bad header")
            return 2
        h = hv.unwrap()
        n = h[0]
        m = h[1]
        c = h[2]
        sq = h[3] == 1
        if n + m > total - pos - 1:
            print(f"error: line {total + 1}: unexpected end of input")
            return 2
        var a: list[str] = []
        var b: list[str] = []
        var ka: list[str] = []
        var kb: list[str] = []
        for k in range(n):
            x = lines[pos + 1 + k]
            a.append(x)
            if sq:
                ka.append(squash(x))
            else:
                ka.append(x)
        for k in range(m):
            x = lines[pos + 1 + n + k]
            b.append(x)
            if sq:
                kb.append(squash(x))
            else:
                kb.append(x)
        if diff(a, b, ka, kb, c):
            changed = true
        pos = pos + 1 + n + m
    if changed:
        return 1
    return 0


def main():
    """Read stdin, print the diffs and exit with the status."""
    text = read_file("/dev/stdin").unwrap_or("")
    var lines: list[str] = []
    if len(text) > 0:
        parts = text.split("\n")
        for k in range(len(parts) - 1):
            lines.append(parts[k])
    code = process(lines)
    exit(code)
```