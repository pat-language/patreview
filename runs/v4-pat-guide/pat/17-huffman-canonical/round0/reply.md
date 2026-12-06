```pat
"""Canonical Huffman encoder and decoder."""

B = 4294967296

def bad(line: int):
    """Report a malformed line and stop.

    line: its number.
    """
    print(f"error: malformed line {line}")
    exit(2)

def is_number(s: str) -> bool:
    """Check the number grammar.

    s: the token.
    returns: true when it is a valid number.
    """
    n = len(s)
    if n == 0 or n > 9:
        return false
    if s[0] == '0':
        return n == 1
    for c in s:
        if not (c >= '0' and c <= '9'):
            return false
    return true

def num(s: str) -> int:
    """Parse a valid number.

    s: the token.
    returns: its value.
    """
    return s.parse_int().unwrap()

def header_num(lines: list[str], i: int, name: str) -> int:
    """Read a line `name K`.

    lines: all lines.
    i: index of the line.
    name: the expected first token.
    returns: K.
    """
    if i >= len(lines):
        bad(len(lines) + 1)
    parts = lines[i].split(" ")
    if len(parts) == 2 and parts[0] == name and is_number(parts[1]):
        return num(parts[1])
    bad(i + 1)
    return 0

def pick(active: list[int], wt: list[int], od: list[int]) -> int:
    """Find the node with the smallest (weight, order).

    active: node ids.
    wt: weights.
    od: orders.
    returns: the chosen id.
    """
    var best = active[0]
    for x in active:
        if wt[x] < wt[best] or (wt[x] == wt[best] and od[x] < od[best]):
            best = x
    return best

def assign(keys: list[int]) -> list[int]:
    """Assign canonical codes.

    keys: sorted len*1000+sym values.
    returns: the codes in the same order.
    """
    var codes: list[int] = []
    var code = 0
    var prev = 0
    for idx, key in enumerate(keys):
        l = key / 1000
        if idx == 0:
            code = 0
        else:
            code = (code + 1) << (l - prev)
        prev = l
        codes.append(code)
    return codes

def bits_str(code: int, l: int) -> str:
    """Write a code as bits.

    code: the value.
    l: its length.
    returns: the 0/1 text.
    """
    var s = ""
    for j in range(l - 1, -1, -1):
        if ((code >> j) & 1) == 1:
            s += "1"
        else:
            s += "0"
    return s

def encode(text: list[str]):
    """Run an ENCODE job.

    text: the text lines.
    """
    var counts = [0 for _ in range(256)]
    for line in text:
        for c in line:
            counts[int(c)] += 1
    counts[10] += len(text)
    var syms: list[int] = []
    for s in range(256):
        if counts[s] > 0:
            syms.append(s)
    m = len(syms)
    if m == 0:
        print("symbols 0")
        print("bits 0")
        print("data -")
        return
    var lens = [0 for _ in range(256)]
    if m == 1:
        lens[syms[0]] = 1
    else:
        var wt: list[int] = [counts[s] for s in syms]
        var od: list[int] = [s for s in syms]
        var par: list[int] = [-1 for _ in syms]
        var active: list[int] = [j for j in range(m)]
        var c = 0
        while len(active) > 1:
            a = pick(active, wt, od)
            active = [x for x in active if x != a]
            b = pick(active, wt, od)
            active = [x for x in active if x != b]
            id = len(wt)
            wt.append(wt[a] + wt[b])
            od.append(256 + c)
            par.append(-1)
            par[a] = id
            par[b] = id
            active.append(id)
            c += 1
        for j in range(m):
            var d = 0
            var x = j
            while par[x] != -1:
                x = par[x]
                d += 1
            lens[syms[j]] = d
    keys = sorted([lens[s] * 1000 + s for s in syms])
    codes = assign(keys)
    var cs = ["" for _ in range(256)]
    print(f"symbols {m}")
    for idx, key in enumerate(keys):
        s = key % 1000
        l = key / 1000
        t = bits_str(codes[idx], l)
        cs[s] = t
        print(f"{s} {l} {t}")
    var bits = ""
    for line in text:
        for c in line:
            bits += cs[int(c)]
        bits += cs[10]
    n = len(bits)
    print(f"bits {n}")
    digits = "0123456789abcdef"
    var out = ""
    for i in range(0, n, 4):
        var v = 0
        for j in range(4):
            if i + j < n and bits[i + j] == '1':
                v = v * 2 + 1
            else:
                v = v * 2
        out += digits[v]
    if n == 0:
        out = "-"
    print(f"data {out}")

def hexval(c: char) -> int:
    """Value of a hex digit.

    c: the digit.
    returns: 0 to 15.
    """
    if c >= '0' and c <= '9':
        return int(c) - 48
    return int(c) - 87

def decode_job(syms: list[int], lens: list[int], n: int, h: str) -> bool:
    """Run a DECODE job.

    syms: symbol values.
    lens: code lengths.
    n: bit count.
    h: the hex data or `-`.
    returns: true when a check failed.
    """
    var seen: set[int] = set()
    for s in syms:
        if s in seen:
            print(f"error: duplicate symbol {s}")
            return true
        seen.add(s)
    var total = 0
    for l in lens:
        total += 1 << (32 - l)
    if total > B:
        print("error: oversubscribed code")
        return true
    var hd = 0
    if h != "-":
        hd = len(h)
    if hd != (n + 3) / 4:
        print("error: bit count mismatch")
        return true
    for i in range(n, hd * 4):
        v = hexval(h[i / 4])
        if ((v >> (3 - i % 4)) & 1) == 1:
            print("error: nonzero padding")
            return true
    keys = sorted([lens[i] * 1000 + syms[i] for i in range(len(syms))])
    codes = assign(keys)
    var cd: dict[int, int] = {}
    var prefixes: set[int] = set()
    for idx, key in enumerate(keys):
        l = key / 1000
        cd[l * B + codes[idx]] = key % 1000
        for q in range(1, l + 1):
            prefixes.add(q * B + (codes[idx] >> (l - q)))
    var out = ""
    var acc = 0
    var accl = 0
    for p in range(n):
        v = hexval(h[p / 4])
        acc = acc * 2 + ((v >> (3 - p % 4)) & 1)
        accl += 1
        key = accl * B + acc
        match cd.get(key):
            case Some(s):
                if s == 92:
                    out += "\\\\"
                elif s == 34:
                    out += "\\\""
                elif s == 10:
                    out += "\\n"
                else:
                    out += str(char(s))
                acc = 0
                accl = 0
            case None:
                if key not in prefixes:
                    print(f"error: invalid code at bit {p}")
                    return true
    if accl > 0:
        print("error: truncated code")
        return true
    print(f"text \"{out}\"")
    return false

def valid_hex(h: str) -> bool:
    """Check a data token.

    h: the token.
    returns: true when `-` or lowercase hex digits.
    """
    if h == "-":
        return true
    if len(h) == 0:
        return false
    for c in h:
        if not ((c >= '0' and c <= '9') or (c >= 'a' and c <= 'f')):
            return false
    return true

def main() throws IoError:
    """Read the jobs from stdin and process them."""
    lines = open("/dev/stdin", "r")?.lines()?
    var i = 0
    var failed = false
    while i < len(lines):
        parts = lines[i].split(" ")
        if len(parts) == 2 and parts[0] == "ENCODE" and is_number(parts[1]):
            k = num(parts[1])
            if i + 1 + k > len(lines):
                bad(len(lines) + 1)
            text = lines[i + 1:i + 1 + k]
            encode(text)
            i += 1 + k
        elif len(parts) == 1 and parts[0] == "DECODE":
            i += 1
            k = header_num(lines, i, "symbols")
            i += 1
            var syms: list[int] = []
            var lens: list[int] = []
            for _ in range(k):
                if i >= len(lines):
                    bad(len(lines) + 1)
                p = lines[i].split(" ")
                if len(p) != 2 or not is_number(p[0]) or not is_number(p[1]):
                    bad(i + 1)
                s = num(p[0])
                l = num(p[1])
                if not (s == 10 or (s >= 32 and s <= 126)):
                    bad(i + 1)
                if l < 1 or l > 32:
                    bad(i + 1)
                syms.append(s)
                lens.append(l)
                i += 1
            n = header_num(lines, i, "bits")
            i += 1
            if i >= len(lines):
                bad(len(lines) + 1)
            dp = lines[i].split(" ")
            if len(dp) != 2 or dp[0] != "data" or not valid_hex(dp[1]):
                bad(i + 1)
            h = dp[1]
            i += 1
            if decode_job(syms, lens, n, h):
                failed = true
        else:
            bad(i + 1)
    if failed:
        exit(1)
    exit(0)
```