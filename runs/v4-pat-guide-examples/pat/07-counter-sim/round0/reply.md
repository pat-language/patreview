```pat
"""Service hall simulation: queueing customers, counters, event log and statistics."""

def is_num(s: str) -> bool:
    """Check for a number of 1 to 9 decimal digits.

    s: the token.
    returns: true when it is a valid number.
    """
    if len(s) < 1 or len(s) > 9:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def is_id(s: str) -> bool:
    """Check for an identifier of a-z and 0-9.

    s: the token.
    returns: true when valid.
    """
    if len(s) < 1:
        return false
    for c in s:
        if not ((c >= 'a' and c <= 'z') or (c >= '0' and c <= '9')):
            return false
    return true

def good_fields(t: list[str]) -> bool:
    """Check the fields of a customer line.

    t: the tokens.
    returns: true when all match their description.
    """
    if len(t) != 5:
        return false
    if not is_num(t[0]) or not is_id(t[1]) or not is_num(t[2]):
        return false
    if t[3] != "vip" and t[3] != "reg":
        return false
    if not is_num(t[4]):
        return false
    if t[2].parse_int().unwrap() < 1 or t[4].parse_int().unwrap() < 1:
        return false
    return true

def fail(n: int, msg: str):
    """Print the validation error and exit with status 2.

    n: the line number.
    msg: the message.
    """
    print(f"error line {n}: {msg}")
    exit(2)

def find_free(kinds: str, occ: list[int], letter: char) -> int:
    """Find the lowest-numbered free counter of a kind.

    kinds: the counter letters.
    occ: the customer on each counter, -1 when free.
    letter: the wanted kind.
    returns: the counter index, or -1.
    """
    for c in range(len(kinds)):
        if kinds[c] == letter and occ[c] == -1:
            return c
    return -1

def main() throws IoError:
    """Read, validate and simulate.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) == 0:
        fail(1, "bad header")
    var kinds = ""
    var ids: list[str] = []
    var arr: list[int] = []
    var svc: list[int] = []
    var pat: list[int] = []
    var vip: list[bool] = []
    var seen: set[str] = set()
    var last = 0
    for i, line in enumerate(lines, 1):
        tokens = [w for w in line.split(" ") if w != ""]
        if i == 1:
            var ok = len(tokens) == 2 and tokens[0] == "counters"
            if ok:
                for c in tokens[1]:
                    if c != 'R' and c != 'V':
                        ok = false
            if not ok:
                fail(1, "bad header")
            kinds = tokens[1]
        else:
            if not good_fields(tokens):
                fail(i, "bad fields")
            if tokens[1] in seen:
                fail(i, f"duplicate id {tokens[1]}")
            t = tokens[0].parse_int().unwrap()
            if t < last:
                fail(i, "unsorted arrival")
            last = t
            seen.add(tokens[1])
            ids.append(tokens[1])
            arr.append(t)
            svc.append(tokens[2].parse_int().unwrap())
            vip.append(tokens[3] == "vip")
            pat.append(tokens[4].parse_int().unwrap())
    n = len(ids)
    nc = len(kinds)
    var occ = [-1 for _ in range(nc)]
    var cserved = [0 for _ in range(nc)]
    var cbusy = [0 for _ in range(nc)]
    var endt = [0 for _ in range(n)]
    var waiting: list[int] = []
    var ptr = 0
    var served = 0
    var abandoned = 0
    var waitsum = 0
    var maxq = 0
    var endtime = 0
    while true:
        var best = -1
        if ptr < n:
            best = arr[ptr]
        for c in range(nc):
            if occ[c] != -1:
                e = endt[occ[c]]
                if best < 0 or e < best:
                    best = e
        for w in waiting:
            d = arr[w] + pat[w]
            if best < 0 or d < best:
                best = d
        if best < 0:
            break
        t = best
        endtime = t
        for c in range(nc):
            if occ[c] != -1 and endt[occ[c]] == t:
                print(f"{t} depart {ids[occ[c]]} {c + 1}")
                occ[c] = -1
        var nw: list[int] = []
        for w in waiting:
            if arr[w] + pat[w] == t:
                print(f"{t} abandon {ids[w]}")
                abandoned += 1
            else:
                nw.append(w)
        waiting = move nw
        while ptr < n and arr[ptr] == t:
            print(f"{t} arrive {ids[ptr]}")
            waiting.append(ptr)
            ptr += 1
        var started = [false for _ in range(n)]
        for pass_no in range(2):
            for w in waiting:
                if vip[w] == (pass_no == 0):
                    var c = -1
                    if vip[w]:
                        c = find_free(kinds, occ, 'V')
                    if c == -1:
                        c = find_free(kinds, occ, 'R')
                    if c != -1:
                        occ[c] = w
                        endt[w] = t + svc[w]
                        started[w] = true
                        cserved[c] += 1
                        cbusy[c] += svc[w]
                        served += 1
                        waitsum += t - arr[w]
                        print(f"{t} start {ids[w]} {c + 1}")
        var nw2: list[int] = []
        for w in waiting:
            if not started[w]:
                nw2.append(w)
        waiting = move nw2
        if len(waiting) > maxq:
            maxq = len(waiting)
    print(f"served {served}")
    print(f"abandoned {abandoned}")
    if served == 0:
        print("mean wait -")
    else:
        q = (waitsum * 200 + served) / (2 * served)
        whole = q / 100
        frac = q % 100
        print(f"mean wait {whole}.{frac:02d}")
    print(f"max queue {maxq}")
    print(f"end {endtime}")
    for c in range(nc):
        print(f"counter {c + 1} {kinds[c]} served {cserved[c]} busy {cbusy[c]}")
```