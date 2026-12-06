"""Minimal line diff in unified format."""

def squash(s: str) -> str:
    """Collapse each run of spaces into one space.

    s: the line.
    returns: the normalized line.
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

def digits(s: str) -> int:
    """Parse a decimal digit string, capped.

    s: the text.
    returns: the value (capped near 10^10), or -1 if not all digits.
    """
    if len(s) == 0:
        return -1
    var v = 0
    for ch in s:
        if ch < '0' or ch > '9':
            return -1
        if v < 1000000000:
            v = v * 10 + (int(ch) - 48)
    return v

def range_text(first: int, count: int, before: int) -> str:
    """Format a hunk range.

    first: lines before the hunk start in this file.
    count: lines covered.
    before: unused marker, same as first.
    returns: the range text.
    """
    if count == 0:
        return f"{before},0"
    if count == 1:
        return f"{first + 1}"
    return f"{first + 1},{count}"

def diff(a: list[str], b: list[str], c: int, sq: bool) -> bool:
    """Diff one case and print it.

    a: file A.
    b: file B.
    c: context size.
    sq: squash mode.
    returns: true if the script has a change.
    """
    n = len(a)
    m = len(b)
    var ea: list[str] = []
    var eb: list[str] = []
    for s in a:
        ea.append(squash(s) if sq else s)
    for s in b:
        eb.append(squash(s) if sq else s)
    w = m + 1
    var tab = [0 for _ in range((n + 1) * w)]
    for ii in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            if ea[ii] == eb[j]:
                tab[ii * w + j] = tab[(ii + 1) * w + j + 1] + 1
            else:
                x = tab[(ii + 1) * w + j]
                y = tab[ii * w + j + 1]
                tab[ii * w + j] = x if x > y else y
    var ops: list[int] = []
    var pa: list[int] = []
    var pb: list[int] = []
    var i = 0
    var j = 0
    while i < n or j < m:
        pa.append(i)
        pb.append(j)
        if i < n and j < m and ea[i] == eb[j]:
            ops.append(0)
            i += 1
            j += 1
        elif i < n and tab[(i + 1) * w + j] == tab[i * w + j]:
            ops.append(1)
            i += 1
        else:
            ops.append(2)
            j += 1
    pa.append(n)
    pb.append(m)
    total = len(ops)
    var dels = 0
    var ins = 0
    var changes: list[int] = []
    for k in range(total):
        if ops[k] == 1:
            dels += 1
        if ops[k] == 2:
            ins += 1
        if ops[k] != 0:
            changes.append(k)
    var g = 0
    while g < len(changes):
        var h = g
        while h + 1 < len(changes) and changes[h + 1] - changes[h] - 1 <= 2 * c:
            h += 1
        start = max(changes[g] - c, 0)
        end = min(changes[h] + c, total - 1)
        var la = 0
        var lb = 0
        for k in range(start, end + 1):
            if ops[k] != 2:
                la += 1
            if ops[k] != 1:
                lb += 1
        ra = range_text(pa[start], la, pa[start])
        rb = range_text(pb[start], lb, pb[start])
        print(f"@@ -{ra} +{rb} @@")
        for k in range(start, end + 1):
            if ops[k] == 0:
                print(" " + a[pa[k]])
            elif ops[k] == 1:
                print("-" + a[pa[k]])
            else:
                print("+" + b[pb[k]])
        g = h + 1
    kept = total - dels - ins
    print(f"{dels} deleted, {ins} inserted, {kept} kept")
    return dels + ins > 0

def main() throws IoError:
    """Read stdin and print the diffs.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    count = len(lines)
    var idx = 0
    var changed = false
    while idx < count:
        parts = lines[idx].split(" ")
        var ok = len(parts) == 4
        var n = 0
        var m = 0
        var c = 0
        var sq = false
        if ok:
            n = digits(parts[0])
            m = digits(parts[1])
            c = digits(parts[2])
            if n < 0 or m < 0 or c < 0 or len(parts[2]) != 1:
                ok = false
            if parts[3] == "squash":
                sq = true
            elif parts[3] != "exact":
                ok = false
        if not ok:
            print(f"error: line {idx + 1}: bad header")
            exit(2)
        if idx + 1 + n + m > count:
            print(f"error: line {count + 1}: unexpected end of input")
            exit(2)
        a = lines[idx + 1:idx + 1 + n]
        b = lines[idx + 1 + n:idx + 1 + n + m]
        if diff(a, b, c, sq):
            changed = true
        idx += 1 + n + m
    if changed:
        exit(1)
    exit(0)
