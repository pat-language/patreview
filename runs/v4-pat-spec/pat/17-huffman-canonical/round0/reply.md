```pat
"""Canonical Huffman encoder and decoder."""

HEX = "0123456789abcdef"


def malformed(l: int):
    """Report a malformed line and stop.

    l: the line number.
    """
    print(f"error: malformed line {l}")
    exit(2)


def parse_num(s: str) -> int:
    """Parse a number as the job grammar defines it.

    s: the token.
    returns: its value, or -1 when it is not a number.
    """
    n = s.byte_len()
    if n == 0 or n > 9:
        return -1
    if n > 1 and int(s.byte(0)) == 48:
        return -1
    var v = 0
    for k in range(n):
        b = int(s.byte(k))
        if b < 48 or b > 57:
            return -1
        v = v * 10 + (b - 48)
    return v


def at(lines: list[str], j: int) -> str:
    """The line at an index, or an empty string past the end.

    lines: all lines.
    j: the index.
    returns: the line.
    """
    if j < len(lines):
        return lines[j]
    return ""


def pick(w: list[int], o: list[int], alive: list[bool], skip: int) -> int:
    """Find the live node with the smallest (weight, order).

    w: weights.
    o: orders.
    alive: which nodes are live.
    skip: a node to ignore.
    returns: the node index.
    """
    var best = -1
    for k in range(len(w)):
        if alive[k] and k != skip:
            if best < 0 or w[k] < w[best] or (w[k] == w[best] and o[k] < o[best]):
                best = k
    return best


def esc(s: int) -> str:
    """Escape one byte for the text line.

    s: the byte value.
    returns: its written form.
    """
    if s == 92:
        return "\\\\"
    if s == 34:
        return "\\\""
    if s == 10:
        return "\\n"
    return str(char(s))


def hexval(b: int) -> int:
    """Value of a lowercase hex digit byte.

    b: the byte.
    returns: 0 to 15, or -1 if not a digit.
    """
    if b >= 48 and b <= 57:
        return b - 48
    if b >= 97 and b <= 102:
        return b - 87
    return -1


def do_encode(lines: list[str], i: int, k: int):
    """Encode K lines starting after line index i and print the result.

    lines: all lines.
    i: index of the ENCODE line.
    k: number of text lines.
    """
    var counts = [0 for q in range(256)]
    for j in range(i + 1, i + 1 + k):
        line = lines[j]
        bl = line.byte_len()
        for q in range(bl):
            counts[int(line.byte(q))] += 1
        counts[10] += 1
    var syms: list[int] = []
    for b in range(256):
        if counts[b] > 0:
            syms.append(b)
    m = len(syms)
    var lens = [0 for q in range(256)]
    if m == 1:
        lens[syms[0]] = 1
    elif m > 1:
        var w: list[int] = []
        var o: list[int] = []
        var lc: list[int] = []
        var rc: list[int] = []
        var alive: list[bool] = []
        for q in range(m):
            w.append(counts[syms[q]])
            o.append(syms[q])
            lc.append(-1)
            rc.append(-1)
            alive.append(true)
        var remaining = m
        var c = 0
        while remaining > 1:
            x = pick(w, o, alive, -1)
            y = pick(w, o, alive, x)
            alive[x] = false
            alive[y] = false
            w.append(w[x] + w[y])
            o.append(256 + c)
            c += 1
            lc.append(x)
            rc.append(y)
            alive.append(true)
            remaining -= 1
        total = len(w)
        var depth = [0 for q in range(total)]
        for nd in range(total - 1, m - 1, -1):
            depth[lc[nd]] = depth[nd] + 1
            depth[rc[nd]] = depth[nd] + 1
        for q in range(m):
            lens[syms[q]] = depth[q]
    var keys: list[int] = []
    for s in syms:
        keys.append(lens[s] * 256 + s)
    keys.sort()
    print(f"symbols {m}")
    var codestr = ["" for q in range(256)]
    var code: list[int] = []
    var prevlen = 0
    var first = true
    for key in keys:
        ln = key / 256
        sym = key % 256
        if first:
            first = false
            for q in range(ln):
                code.append(0)
        else:
            var p = len(code) - 1
            while p >= 0:
                if code[p] == 0:
                    code[p] = 1
                    break
                code[p] = 0
                p -= 1
            for q in range(ln - prevlen):
                code.append(0)
        prevlen = ln
        cs = "".join(["1" if v == 1 else "0" for v in code])
        codestr[sym] = cs
        print(f"{sym} {ln} {cs}")
    var parts: list[str] = []
    var cur = 0
    var cnt = 0
    var nb = 0
    for j in range(i + 1, i + 1 + k):
        line = lines[j]
        bl = line.byte_len()
        for q in range(bl + 1):
            b = 10 if q == bl else int(line.byte(q))
            cs = codestr[b]
            for z in range(cs.byte_len()):
                cur = cur * 2 + (1 if int(cs.byte(z)) == 49 else 0)
                cnt += 1
                nb += 1
                if cnt == 4:
                    parts.append(HEX.slice(cur, cur + 1))
                    cur = 0
                    cnt = 0
    if cnt > 0:
        cur = cur << (4 - cnt)
        parts.append(HEX.slice(cur, cur + 1))
    print(f"bits {nb}")
    if nb == 0:
        print("data -")
    else:
        print("data " + "".join(parts))


def do_decode(lines: list[str], i0: int) -> int:
    """Read, check and print one DECODE job.

    lines: all lines.
    i0: index of the DECODE line.
    returns: twice the next line index, plus 1 if a check failed.
    """
    var j = i0 + 1
    p = at(lines, j).split(" ")
    if len(p) != 2 or p[0] != "symbols":
        malformed(j + 1)
        return 0
    kk = parse_num(p[1])
    if kk < 0:
        malformed(j + 1)
        return 0
    j += 1
    var sy: list[int] = []
    var ln: list[int] = []
    for t in range(kk):
        q = at(lines, j).split(" ")
        if len(q) != 2:
            malformed(j + 1)
            return 0
        s = parse_num(q[0])
        l = parse_num(q[1])
        if not (s == 10 or (s >= 32 and s <= 126)) or l < 1 or l > 32:
            malformed(j + 1)
            return 0
        sy.append(s)
        ln.append(l)
        j += 1
    pb = at(lines, j).split(" ")
    if len(pb) != 2 or pb[0] != "bits":
        malformed(j + 1)
        return 0
    nbits = parse_num(pb[1])
    if nbits < 0:
        malformed(j + 1)
        return 0
    j += 1
    pd = at(lines, j).split(" ")
    if len(pd) != 2 or pd[0] != "data" or pd[1].byte_len() == 0:
        malformed(j + 1)
        return 0
    h = pd[1]
    var digits: list[int] = []
    if h != "-":
        for q in range(h.byte_len()):
            v = hexval(int(h.byte(q)))
            if v < 0:
                malformed(j + 1)
                return 0
            digits.append(v)
    nxt = (j + 1) * 2
    fail = nxt + 1
    var seen = [false for q in range(128)]
    for t in range(len(sy)):
        if seen[sy[t]]:
            print(f"error: duplicate symbol {sy[t]}")
            return fail
        seen[sy[t]] = true
    var tot = 0
    for t in range(len(sy)):
        tot += 1 << (32 - ln[t])
    if tot > (1 << 32):
        print("error: oversubscribed code")
        return fail
    hl = len(digits)
    if hl != (nbits + 3) / 4:
        print("error: bit count mismatch")
        return fail
    for pp in range(nbits, 4 * hl):
        if ((digits[pp / 4] >> (3 - pp % 4)) & 1) == 1:
            print("error: nonzero padding")
            return fail
    var keys: list[int] = []
    for t in range(len(sy)):
        keys.append(ln[t] * 256 + sy[t])
    keys.sort()
    var cm: dict[int, int] = {}
    var ps: set[int] = set()
    var code = 0
    var prevlen = 0
    var first = true
    for key in keys:
        l = key / 256
        s = key % 256
        if first:
            first = false
            code = 0
        else:
            code = (code + 1) << (l - prevlen)
        prevlen = l
        cm.set((l << 32) | code, s)
        for q in range(1, l + 1):
            ps.add((q << 32) | (code >> (l - q)))
    var out: list[str] = []
    var acc = 0
    var alen = 0
    for pp in range(nbits):
        bit = (digits[pp / 4] >> (3 - pp % 4)) & 1
        acc = acc * 2 + bit
        alen += 1
        key = (alen << 32) | acc
        if cm.contains(key):
            out.append(esc(cm.get(key).unwrap()))
            acc = 0
            alen = 0
        elif not ps.contains(key):
            print(f"error: invalid code at bit {pp}")
            return fail
    if alen > 0:
        print("error: truncated code")
        return fail
    t = "".join(out)
    print("text \"" + t + "\"")
    return nxt


def main():
    """Read all jobs from stdin and process them."""
    text = read_file("/dev/stdin").unwrap_or("")
    parts = text.split("\n")
    lines = parts[0:len(parts) - 1]
    n = len(lines)
    var i = 0
    var failed = false
    while i < n:
        line = lines[i]
        if line == "DECODE":
            r = do_decode(lines, i)
            i = r / 2
            if r % 2 == 1:
                failed = true
        else:
            p = line.split(" ")
            if len(p) == 2 and p[0] == "ENCODE" and parse_num(p[1]) >= 0:
                k = parse_num(p[1])
                if i + 1 + k > n:
                    malformed(n + 1)
                    return
                do_encode(lines, i, k)
                i = i + 1 + k
            else:
                malformed(i + 1)
                return
    if failed:
        exit(1)
    exit(0)
```