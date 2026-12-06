"""Service hall simulation."""

def toks(line: str) -> list[str]:
    """Split a line on spaces.

    line: the text.
    returns: the non-empty tokens.
    """
    return [w for w in line.split(" ") if w != ""]

def is_num(s: str) -> bool:
    """Check for 1 to 9 digits.

    s: the token.
    returns: true when valid.
    """
    if len(s) < 1 or len(s) > 9:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def is_id(s: str) -> bool:
    """Check for a valid id.

    s: the token.
    returns: true when valid.
    """
    if len(s) < 1:
        return false
    for c in s:
        if not ((c >= 'a' and c <= 'z') or (c >= '0' and c <= '9')):
            return false
    return true

def fail(n: int, msg: str):
    """Report an error and exit.

    n: line number.
    msg: message.
    """
    print(f"error line {n}: {msg}")
    exit(2)

def main() throws IoError:
    """Read the input, simulate, print.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) == 0:
        fail(1, "bad header")
    h = toks(lines[0])
    var ok = len(h) == 2 and h[0] == "counters"
    if ok:
        for c in h[1]:
            if c != 'R' and c != 'V':
                ok = false
    if not ok:
        fail(1, "bad header")
    kinds = list(h[1])
    nc = len(kinds)
    var ids: list[str] = []
    var at: list[int] = []
    var svc: list[int] = []
    var vip: list[bool] = []
    var pat: list[int] = []
    var seen: set[str] = set()
    for i in range(1, len(lines)):
        n = i + 1
        t = toks(lines[i])
        if len(t) != 5 or not is_num(t[0]) or not is_id(t[1]) or not is_num(t[2]) or not (t[3] == "vip" or t[3] == "reg") or not is_num(t[4]):
            fail(n, "bad fields")
        sv = t[2].parse_int().unwrap()
        pt = t[4].parse_int().unwrap()
        tt = t[0].parse_int().unwrap()
        if sv < 1 or pt < 1:
            fail(n, "bad fields")
        if t[1] in seen:
            fail(n, f"duplicate id {t[1]}")
        if len(at) > 0 and tt < at[len(at) - 1]:
            fail(n, "unsorted arrival")
        seen.add(t[1])
        ids.append(t[1])
        at.append(tt)
        svc.append(sv)
        vip.append(t[3] == "vip")
        pat.append(pt)
    m = len(ids)
    var endt: list[int] = [-1 for _ in range(nc)]
    var who: list[int] = [-1 for _ in range(nc)]
    var cnt: list[int] = [0 for _ in range(nc)]
    var busy: list[int] = [0 for _ in range(nc)]
    var waiting: list[int] = []
    var next_arr = 0
    var served = 0
    var aband = 0
    var wsum = 0
    var maxq = 0
    var last = 0
    var done = 0
    while true:
        var t = -1
        if next_arr < m:
            t = at[next_arr]
        for c in range(nc):
            if endt[c] >= 0 and (t < 0 or endt[c] < t):
                t = endt[c]
        for w in waiting:
            x = at[w] + pat[w]
            if t < 0 or x < t:
                t = x
        if t < 0:
            break
        last = t
        for c in range(nc):
            if endt[c] == t:
                print(f"{t} depart {ids[who[c]]} {c + 1}")
                endt[c] = -1
                who[c] = -1
        var rest: list[int] = []
        for w in waiting:
            if at[w] + pat[w] == t:
                print(f"{t} abandon {ids[w]}")
                aband += 1
            else:
                rest.append(w)
        waiting = move rest
        while next_arr < m and at[next_arr] == t:
            print(f"{t} arrive {ids[next_arr]}")
            waiting.append(next_arr)
            next_arr += 1
        var left: list[int] = []
        for ph in range(2):
            for w in waiting:
                if vip[w] != (ph == 0):
                    continue
                var pick = -1
                if vip[w]:
                    for c in range(nc):
                        if pick < 0 and endt[c] < 0 and kinds[c] == 'V':
                            pick = c
                if pick < 0:
                    for c in range(nc):
                        if pick < 0 and endt[c] < 0 and kinds[c] == 'R':
                            pick = c
                if pick < 0:
                    left.append(w)
                else:
                    endt[pick] = t + svc[w]
                    who[pick] = w
                    cnt[pick] += 1
                    busy[pick] += svc[w]
                    served += 1
                    wsum += t - at[w]
                    print(f"{t} start {ids[w]} {pick + 1}")
        waiting = sorted(left)
        if len(waiting) > maxq:
            maxq = len(waiting)
    print(f"served {served}")
    print(f"abandoned {aband}")
    if served == 0:
        print("mean wait -")
    else:
        q = (wsum * 200 + served) / (2 * served)
        fr = q % 100
        print(f"mean wait {q / 100}.{fr:02d}")
    print(f"max queue {maxq}")
    print(f"end {last}")
    for c in range(nc):
        print(f"counter {c + 1} {kinds[c]} served {cnt[c]} busy {busy[c]}")
