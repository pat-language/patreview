```pat
"""Service hall simulation."""

def tokens(line: str) -> list[str]:
    """Split a line on spaces, dropping empty pieces.

    line: the text.
    returns: the tokens.
    """
    var out: list[str] = []
    for p in line.split(" "):
        if len(p) > 0:
            out.append(p)
    return out

def is_num(s: str) -> bool:
    """Tell whether s is a number of 1 to 9 digits.

    s: the token.
    returns: true if it is.
    """
    if len(s) < 1 or len(s) > 9:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def valid_id(s: str) -> bool:
    """Tell whether s is a valid id.

    s: the token.
    returns: true if it is.
    """
    if len(s) < 1:
        return false
    for c in s:
        if not ((c >= 'a' and c <= 'z') or (c >= '0' and c <= '9')):
            return false
    return true

def fail(n: int, m: str):
    """Print an error and exit with status 2.

    n: the line number.
    m: the message.
    """
    print(f"error line {n}: {m}")
    exit(2)

def find_free(busy: list[int], kinds: str, want: char) -> int:
    """Lowest free counter of a kind.

    busy: the customer at each counter, -1 if free.
    kinds: the counter letters.
    want: the letter wanted.
    returns: the counter index, -1 if none.
    """
    for i in range(len(busy)):
        if busy[i] < 0 and kinds[i] == want:
            return i
    return -1

def main():
    """Read the hall description and simulate it."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    if len(lines) > 0:
        lines.pop()
    if len(lines) == 0:
        fail(1, "bad header")
    var h = tokens(lines[0])
    var ok = len(h) == 2 and h[0] == "counters" and len(h[1]) > 0
    if ok:
        for c in h[1]:
            if c != 'R' and c != 'V':
                ok = false
    if not ok:
        fail(1, "bad header")
    var kinds = h[1]
    var ts: list[int] = []
    var ids: list[str] = []
    var svc: list[int] = []
    var vip: list[bool] = []
    var pat: list[int] = []
    var seen: set[str] = set()
    for li in range(1, len(lines)):
        var tk = tokens(lines[li])
        var good = len(tk) == 5
        if good:
            good = is_num(tk[0]) and valid_id(tk[1]) and is_num(tk[2]) and is_num(tk[4])
        if good:
            good = (tk[3] == "vip" or tk[3] == "reg")
        if good:
            good = tk[2].parse_int().unwrap() >= 1 and tk[4].parse_int().unwrap() >= 1
        if not good:
            fail(li + 1, "bad fields")
        if seen.contains(tk[1]):
            fail(li + 1, "duplicate id " + tk[1])
        var t = tk[0].parse_int().unwrap()
        if len(ts) > 0 and t < ts[len(ts) - 1]:
            fail(li + 1, "unsorted arrival")
        seen.add(tk[1])
        ts.append(t)
        ids.append(tk[1])
        svc.append(tk[2].parse_int().unwrap())
        vip.append(tk[3] == "vip")
        pat.append(tk[4].parse_int().unwrap())
    var n = len(ts)
    var s = len(kinds)
    var busy: list[int] = []
    var endt: list[int] = []
    var cnt: list[int] = []
    var bsum: list[int] = []
    for i in range(s):
        busy.append(-1)
        endt.append(0)
        cnt.append(0)
        bsum.append(0)
    var waiting: list[int] = []
    var ni = 0
    var served = 0
    var aband = 0
    var waitsum = 0
    var maxq = 0
    var last = 0
    while true:
        var best = -1
        if ni < n:
            best = ts[ni]
        for c in range(s):
            if busy[c] >= 0 and (best < 0 or endt[c] < best):
                best = endt[c]
        for w in waiting:
            var a = ts[w] + pat[w]
            if best < 0 or a < best:
                best = a
        if best < 0:
            break
        var t = best
        last = t
        for c in range(s):
            if busy[c] >= 0 and endt[c] == t:
                print(f"{t} depart {ids[busy[c]]} {c + 1}")
                busy[c] = -1
        var nw: list[int] = []
        for w in waiting:
            if ts[w] + pat[w] == t:
                print(f"{t} abandon {ids[w]}")
                aband += 1
            else:
                nw.append(w)
        waiting = move nw
        while ni < n and ts[ni] == t:
            print(f"{t} arrive {ids[ni]}")
            waiting.append(ni)
            ni += 1
        var order: list[int] = []
        for w in waiting:
            if vip[w]:
                order.append(w)
        for w in waiting:
            if not vip[w]:
                order.append(w)
        var started: set[int] = set()
        for w in order:
            var c = -1
            if vip[w]:
                c = find_free(busy, kinds, 'V')
            if c < 0:
                c = find_free(busy, kinds, 'R')
            if c >= 0:
                busy[c] = w
                endt[c] = t + svc[w]
                waitsum += t - ts[w]
                served += 1
                cnt[c] += 1
                bsum[c] += svc[w]
                started.add(w)
                print(f"{t} start {ids[w]} {c + 1}")
        var rest: list[int] = []
        for w in waiting:
            if not started.contains(w):
                rest.append(w)
        waiting = move rest
        if len(waiting) > maxq:
            maxq = len(waiting)
    print(f"served {served}")
    print(f"abandoned {aband}")
    if served == 0:
        print("mean wait -")
    else:
        var q = (waitsum * 200 + served) / (2 * served)
        print(f"mean wait {q / 100}.{q % 100:02d}")
    print(f"max queue {maxq}")
    print(f"end {last}")
    for c in range(s):
        print(f"counter {c + 1} {kinds[c]} served {cnt[c]} busy {bsum[c]}")
```