"""Canonical Huffman encoder and decoder."""

def is_num(s: str) -> bool:
    """Tell whether s is a valid number token.

    s: the token.
    returns: true for 0 or a digit string without leading zero, at most 9 digits.
    """
    if len(s) == 0 or len(s) > 9:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    if len(s) > 1 and s[0] == '0':
        return false
    return true

def hexval(c: char) -> int:
    """Value of a lowercase hex digit, or -1.

    c: the character.
    returns: 0..15 or -1.
    """
    if c >= '0' and c <= '9':
        return int(c) - 48
    if c >= 'a' and c <= 'f':
        return int(c) - 97 + 10
    return -1

def is_data(s: str) -> bool:
    """Tell whether s is a valid data operand.

    s: the text after `data `.
    returns: true for - or lowercase hex digits.
    """
    if s == "-":
        return true
    if len(s) == 0:
        return false
    for c in s:
        if hexval(c) < 0:
            return false
    return true

def inc_code(code: str) -> str:
    """Add one to a binary string.

    code: the bits.
    returns: the incremented bits, same width.
    """
    var cs = list(code)
    var k = len(cs) - 1
    while k >= 0:
        if cs[k] == '0':
            cs[k] = '1'
            break
        cs[k] = '0'
        k -= 1
    return "".join([str(c) for c in cs])

def zeros(n: int) -> str:
    """A string of n zeros.

    n: the count.
    returns: the zeros.
    """
    return "".join(["0" for _ in range(n)])

def encode_job(lines: list[str], i: int, k: int) -> int:
    """Run an ENCODE job whose header is at index i.

    lines: all lines.
    i: index of the header.
    k: number of text lines.
    returns: next index, or minus the malformed line number.
    """
    n = len(lines)
    if i + 1 + k > n:
        return -(n + 1)
    var counts = [0 for _ in range(256)]
    for j in range(k):
        for c in lines[i + 1 + j]:
            counts[int(c)] += 1
        counts[10] += 1
    var w: list[int] = []
    var ord: list[int] = []
    var parent: list[int] = []
    var active: list[bool] = []
    for b in range(256):
        if counts[b] > 0:
            w.append(counts[b])
            ord.append(b)
            parent.append(-1)
            active.append(true)
    nleaf = len(w)
    var remaining = nleaf
    var made = 0
    while remaining > 1:
        var picks: list[int] = []
        for _ in range(2):
            var best = -1
            for x in range(len(w)):
                if active[x]:
                    if best < 0 or w[x] < w[best] or (w[x] == w[best] and ord[x] < ord[best]):
                        best = x
            active[best] = false
            picks.append(best)
        w.append(w[picks[0]] + w[picks[1]])
        ord.append(256 + made)
        made += 1
        parent.append(-1)
        active.append(true)
        parent[picks[0]] = len(w) - 1
        parent[picks[1]] = len(w) - 1
        remaining -= 1
    var syms: list[(int, int)] = []
    for x in range(nleaf):
        var d = 0
        var y = x
        while parent[y] >= 0:
            y = parent[y]
            d += 1
        if nleaf == 1:
            d = 1
        syms.append((d, ord[x]))
    syms.sort()
    var codes: dict[int, str] = {}
    var cur = ""
    var out: list[str] = [f"symbols {nleaf}"]
    for idx in range(len(syms)):
        ln = syms[idx][0]
        if idx == 0:
            cur = zeros(ln)
        else:
            cur = inc_code(cur) + zeros(ln - syms[idx - 1][0])
        codes[syms[idx][1]] = cur
        out.append(f"{syms[idx][1]} {ln} {cur}")
    var parts: list[str] = []
    for j in range(k):
        for c in lines[i + 1 + j]:
            parts.append(codes[int(c)])
        parts.append(codes[10])
    var bits = "".join(parts)
    nb = len(bits)
    var hexs: list[str] = []
    digits = "0123456789abcdef"
    var p = 0
    while p < nb:
        var v = 0
        for q in range(4):
            v = v * 2
            if p + q < nb and bits[p + q] == '1':
                v += 1
        hexs.append(str(digits[v]))
        p += 4
    out.append(f"bits {nb}")
    var h = "".join(hexs)
    if nb == 0:
        h = "-"
    out.append(f"data {h}")
    print("\n".join(out))
    return i + 1 + k

def decode_job(lines: list[str], i: int, flags: var list[int]) -> int:
    """Run a DECODE job whose first line is at index i.

    lines: all lines.
    i: index of the DECODE line.
    flags: flags[0] is set to 1 when a check fails.
    returns: next index, or minus the malformed line number.
    """
    n = len(lines)
    if i + 1 >= n:
        return -(n + 1)
    l1 = lines[i + 1]
    if not (l1.starts_with("symbols ") and is_num(l1[8:])):
        return -(i + 2)
    k = int(l1[8:])
    var symv: list[int] = []
    var lenv: list[int] = []
    for j in range(k):
        idx = i + 2 + j
        if idx >= n:
            return -(n + 1)
        parts = lines[idx].split(" ")
        if len(parts) != 2 or not is_num(parts[0]) or not is_num(parts[1]):
            return -(idx + 1)
        s = int(parts[0])
        l = int(parts[1])
        if not (s == 10 or (s >= 32 and s <= 126)) or l < 1 or l > 32:
            return -(idx + 1)
        symv.append(s)
        lenv.append(l)
    bi = i + 2 + k
    if bi >= n:
        return -(n + 1)
    lb = lines[bi]
    if not (lb.starts_with("bits ") and is_num(lb[5:])):
        return -(bi + 1)
    nbits = int(lb[5:])
    if bi + 1 >= n:
        return -(n + 1)
    ld = lines[bi + 1]
    if not (ld.starts_with("data ") and is_data(ld[5:])):
        return -(bi + 2)
    h = ld[5:]
    nxt = bi + 2
    msg = check_decode(symv, lenv, nbits, h)
    if msg.starts_with("error"):
        flags[0] = 1
    print(msg)
    return nxt

def check_decode(symv: list[int], lenv: list[int], nbits: int, h: str) -> str:
    """Perform the DECODE checks and decode.

    symv: symbols in input order.
    lenv: their lengths.
    nbits: declared bit count.
    h: the data operand.
    returns: the output line.
    """
    var seen: set[int] = set()
    for s in symv:
        if s in seen:
            return f"error: duplicate symbol {s}"
        seen.add(s)
    var total = 0
    for l in lenv:
        total += 1 << (32 - l)
    if total > (1 << 32):
        return "error: oversubscribed code"
    var digs: list[int] = []
    if h != "-":
        for c in h:
            digs.append(hexval(c))
    if len(digs) != (nbits + 3) / 4:
        return "error: bit count mismatch"
    for p in range(nbits, len(digs) * 4):
        if (digs[p / 4] >> (3 - p % 4)) & 1 == 1:
            return "error: nonzero padding"
    var order: list[(int, int)] = []
    for x in range(len(symv)):
        order.append((lenv[x], symv[x]))
    order.sort()
    var cv: list[int] = []
    var cl: list[int] = []
    var cs: list[int] = []
    var code = 0
    for x in range(len(order)):
        if x == 0:
            code = 0
        else:
            code = (code + 1) << (order[x][0] - order[x - 1][0])
        cv.append(code)
        cl.append(order[x][0])
        cs.append(order[x][1])
    var acc = 0
    var alen = 0
    var res = ""
    for p in range(nbits):
        acc = acc * 2 + ((digs[p / 4] >> (3 - p % 4)) & 1)
        alen += 1
        var found = -1
        var prefix = false
        for x in range(len(cv)):
            if cl[x] == alen and cv[x] == acc:
                found = cs[x]
                break
            if cl[x] > alen and (cv[x] >> (cl[x] - alen)) == acc:
                prefix = true
        if found >= 0:
            if found == 10:
                res += "\\n"
            elif found == 92:
                res += "\\\\"
            elif found == 34:
                res += "\\\""
            else:
                res += str(char(found))
            acc = 0
            alen = 0
        elif not prefix:
            return f"error: invalid code at bit {p}"
    if alen > 0:
        return "error: truncated code"
    return f"text \"{res}\""

def main() throws IoError:
    """Process the jobs on stdin.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    var lines = text.split("\n")
    if len(lines) > 0:
        lines.pop()
    var flags = [0]
    var i = 0
    n = len(lines)
    var bad = 0
    while i < n:
        s = lines[i]
        var r = 0
        if s.starts_with("ENCODE ") and is_num(s[7:]):
            r = encode_job(lines, i, int(s[7:]))
        elif s == "DECODE":
            r = decode_job(lines, i, flags)
        else:
            r = -(i + 1)
        if r < 0:
            bad = -r
            break
        i = r
    if bad > 0:
        print(f"error: malformed line {bad}")
        exit(2)
    exit(flags[0])
