```pat
"""Minimal line diff in unified format for pairs of files read from stdin."""

def is_digits(s: str) -> bool:
    """Tell whether a string is one or more decimal digits.

    s: the text.
    returns: true when non-empty and all digits.
    """
    if len(s) == 0:
        return false
    for ch in s:
        if ch < '0' or ch > '9':
            return false
    return true

def squash(s: str) -> str:
    """Collapse each run of spaces into one space.

    s: the text.
    returns: the collapsed text.
    """
    var out = ""
    var prev = false
    for ch in s:
        if ch == ' ':
            if not prev:
                out += " "
            prev = true
        else:
            out += str(ch)
            prev = false
    return out

def rng(first: int, ln: int, p: int) -> str:
    """Format a hunk range.

    first: number of the first covered line.
    ln: number of covered lines.
    p: lines before the position, used when ln is 0.
    returns: the range text.
    """
    if ln == 0:
        return f"{p},0"
    if ln == 1:
        return f"{first}"
    return f"{first},{ln}"

def main() throws IoError:
    """Read the cases and print their diffs.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    total = len(lines)
    var idx = 0
    var anychange = false
    while idx < total:
        f = lines[idx].split(" ")
        var ok = len(f) == 4
        if ok:
            ok = is_digits(f[0]) and is_digits(f[1]) and len(f[2]) == 1 and is_digits(f[2]) and (f[3] == "exact" or f[3] == "squash")
        if ok:
            ok = f[0].parse_int().is_some() and f[1].parse_int().is_some()
        if not ok:
            print(f"error: line {idx + 1}: bad header")
            exit(2)
        n = f[0].parse_int().unwrap()
        m = f[1].parse_int().unwrap()
        c = f[2].parse_int().unwrap()
        sq = f[3] == "squash"
        if idx + 1 + n + m > total:
            print(f"error: line {total + 1}: unexpected end of input")
            exit(2)
        a = lines[idx + 1:idx + 1 + n]
        b = lines[idx + 1 + n:idx + 1 + n + m]
        idx += 1 + n + m
        var ka: list[str] = []
        var kb: list[str] = []
        for s in a:
            ka.append(squash(s) if sq else s)
        for s in b:
            kb.append(squash(s) if sq else s)
        w = m + 1
        var cost = [0 for _ in range((n + 1) * (m + 1))]
        for ri in range(n + 1):
            i = n - ri
            for rj in range(m + 1):
                j = m - rj
                if i == n:
                    cost[i * w + j] = m - j
                elif j == m:
                    cost[i * w + j] = n - i
                else:
                    var best = 1 + cost[(i + 1) * w + j]
                    ins = 1 + cost[i * w + j + 1]
                    if ins < best:
                        best = ins
                    if ka[i] == kb[j] and cost[(i + 1) * w + j + 1] < best:
                        best = cost[(i + 1) * w + j + 1]
                    cost[i * w + j] = best
        var ops: list[int] = []
        var opa: list[int] = []
        var opb: list[int] = []
        var i = 0
        var j = 0
        var dels = 0
        var inss = 0
        var keeps = 0
        while i < n or j < m:
            cur = cost[i * w + j]
            opa.append(i)
            opb.append(j)
            if i < n and j < m and ka[i] == kb[j] and cost[(i + 1) * w + j + 1] == cur:
                ops.append(0)
                keeps += 1
                i += 1
                j += 1
            elif i < n and 1 + cost[(i + 1) * w + j] == cur:
                ops.append(1)
                dels += 1
                i += 1
            else:
                ops.append(2)
                inss += 1
                j += 1
        var ch: list[int] = []
        for k in range(len(ops)):
            if ops[k] != 0:
                ch.append(k)
        if len(ch) > 0:
            anychange = true
        var g = 0
        while g < len(ch):
            var h = g
            while h + 1 < len(ch) and ch[h + 1] - ch[h] - 1 <= 2 * c:
                h += 1
            s = ch[g]
            e = ch[h]
            lo = max(s - c, 0)
            hi = min(len(ops) - 1, e + c)
            var la = 0
            var lb = 0
            for k in range(lo, hi + 1):
                if ops[k] != 2:
                    la += 1
                if ops[k] != 1:
                    lb += 1
            ra = rng(opa[lo] + 1, la, opa[lo])
            rb = rng(opb[lo] + 1, lb, opb[lo])
            print(f"@@ -{ra} +{rb} @@")
            for k in range(lo, hi + 1):
                if ops[k] == 0:
                    print(" " + a[opa[k]])
                elif ops[k] == 1:
                    print("-" + a[opa[k]])
                else:
                    print("+" + b[opb[k]])
            g = h + 1
        print(f"{dels} deleted, {inss} inserted, {keeps} kept")
    if anychange:
        exit(1)
    exit(0)
```