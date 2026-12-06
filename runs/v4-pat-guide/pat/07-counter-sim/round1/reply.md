The compile error came from `pass`, which is a keyword in pat, so I renamed that loop variable to `phase`. I also removed a redundant `is_num(tk[3]) == false` check from the field validation. The rest is unchanged, and I haven't compiled or run it.

```pat
"""Service hall simulation."""

def is_num(s: str) -> bool:
    """Check that a token is a number of 1 to 9 digits.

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
    """Check that a token is a valid id.

    s: the token.
    returns: true when valid.
    """
    if len(s) < 1:
        return false
    for c in s:
        if not ((c >= 'a' and c <= 'z') or (c >= '0' and c <= '9')):
            return false
    return true

def toks(line: str) -> list[str]:
    """Split a line into tokens.

    line: the text.
    returns: the non-empty tokens.
    """
    return [w for w in line.split(" ") if w != ""]

def main() throws IoError:
    """Read the input, validate, simulate and print.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) == 0:
        print("error line 1: bad header")
        exit(2)
    h = toks(lines[0])
    var hok = len(h) == 2 and h[0] == "counters"
    if hok:
        for c in h[1]:
            if c != 'R' and c != 'V':
                hok = false
    if not hok:
        print("error line 1: bad header")
        exit(2)
    var kinds: list[char] = []
    for c in h[1]:
        kinds.append(c)
    var at: list[int] = []
    var svc: list[int] = []
    var pat: list[int] = []
    var vip: list[bool] = []
    var ids: list[str] = []
    var seen: set[str] = set()
    var prev = 0
    for i in range(1, len(lines)):
        ln = i + 1
        tk = toks(lines[i])
        var ok = len(tk) == 5
        if ok:
            ok = is_num(tk[0]) and is_id(tk[1]) and is_num(tk[2]) and (tk[3] == "vip" or tk[3] == "reg") and is_num(tk[4])
        if ok:
            if tk[2].parse_int().unwrap() < 1 or tk[4].parse_int().unwrap() < 1:
                ok = false
        if not ok:
            print(f"error line {ln}: bad fields")
            exit(2)
        if tk[1] in seen:
            print(f"error line {ln}: duplicate id {tk[1]}")
            exit(2)
        t0 = tk[0].parse_int().unwrap()
        if t0 < prev:
            print(f"error line {ln}: unsorted arrival")
            exit(2)
        prev = t0
        seen.add(tk[1])
        at.append(t0)
        ids.append(tk[1])
        svc.append(tk[2].parse_int().unwrap())
        vip.append(tk[3] == "vip")
        pat.append(tk[4].parse_int().unwrap())
    n = len(at)
    s = len(kinds)
    var busy = [false for _ in range(s)]
    var endt = [0 for _ in range(s)]
    var occ = [0 for _ in range(s)]
    var cserved = [0 for _ in range(s)]
    var cbusy = [0 for _ in range(s)]
    var waiting: list[int] = []
    var nxt = 0
    var served = 0
    var aband = 0
    var waitsum = 0
    var maxq = 0
    var last = 0
    while true:
        var anyb = false
        for c in range(s):
            if busy[c]:
                anyb = true
        if nxt >= n and len(waiting) == 0 and not anyb:
            break
        var t = -1
        if nxt < n:
            t = at[nxt]
        for c in range(s):
            if busy[c] and (t < 0 or endt[c] < t):
                t = endt[c]
        for w in waiting:
            x = at[w] + pat[w]
            if t < 0 or x < t:
                t = x
        last = t
        for c in range(s):
            if busy[c] and endt[c] == t:
                print(f"{t} depart {ids[occ[c]]} {c + 1}")
                busy[c] = false
        var nw: list[int] = []
        for w in waiting:
            if at[w] + pat[w] == t:
                print(f"{t} abandon {ids[w]}")
                aband += 1
            else:
                nw.append(w)
        waiting = move nw
        while nxt < n and at[nxt] == t:
            print(f"{t} arrive {ids[nxt]}")
            waiting.append(nxt)
            nxt += 1
        var started: set[int] = set()
        for phase in range(2):
            for w in waiting:
                if (vip[w] and phase == 0) or ((not vip[w]) and phase == 1):
                    var pick = -1
                    if vip[w]:
                        for c in range(s):
                            if pick < 0 and (not busy[c]) and kinds[c] == 'V':
                                pick = c
                    if pick < 0:
                        for c in range(s):
                            if pick < 0 and (not busy[c]) and kinds[c] == 'R':
                                pick = c
                    if pick >= 0:
                        busy[pick] = true
                        endt[pick] = t + svc[w]
                        occ[pick] = w
                        print(f"{t} start {ids[w]} {pick + 1}")
                        served += 1
                        waitsum += t - at[w]
                        cserved[pick] += 1
                        cbusy[pick] += svc[w]
                        started.add(w)
        var nw2: list[int] = []
        for w in waiting:
            if not (w in started):
                nw2.append(w)
        waiting = move nw2
        if len(waiting) > maxq:
            maxq = len(waiting)
    print(f"served {served}")
    print(f"abandoned {aband}")
    if served == 0:
        print("mean wait -")
    else:
        hund = (waitsum * 200 + served) / (2 * served)
        whole = hund / 100
        frac = hund % 100
        print(f"mean wait {whole}.{frac:02d}")
    print(f"max queue {maxq}")
    print(f"end {last}")
    for c in range(s):
        k = str(kinds[c])
        print(f"counter {c + 1} {k} served {cserved[c]} busy {cbusy[c]}")
```