```pat
"""Canonical Huffman encoder and decoder driven by jobs on stdin."""

def bad(l: int):
    """Report a malformed line and stop.

    l: the line number.
    """
    print(f"error: malformed line {l}")
    exit(2)

def line_at(lines: list[str], idx: int) -> str:
    """Fetch a line or report the malformed line after the end.

    lines: all lines.
    idx: zero-based index.
    returns: the line.
    """
    if idx >= len(lines):
        bad(idx + 1)
        return ""
    return lines[idx]

def num(s: str) -> int:
    """Parse a grammar number.

    s: the token.
    returns: the value, or -1 if not a number.
    """
    if s == "0":
        return 0
    if len(s) < 1 or len(s) > 9:
        return -1
    if s[0] == '0':
        return -1
    for c in s:
        if c < '0' or c > '9':
            return -1
    return s.parse_int().unwrap_or(-1)

def pair_num(line: str, word: str, idx: int) -> int:
    """Parse a line `word N` or report it malformed.

    line: the line.
    word: the expected first token.
    idx: zero-based index of the line.
    returns: N.
    """
    parts = line.split(" ")
    if len(parts) != 2 or parts[0] != word:
        bad(idx + 1)
        return 0
    v = num(parts[1])
    if v < 0:
        bad(idx + 1)
    return v

def less(w: list[int], o: list[int], x: int, y: int) -> bool:
    """Compare two nodes by (weight, order).

    w: weights.
    o: orders.
    x: first node.
    y: second node.
    returns: true when x is smaller.
    """
    if w[x] != w[y]:
        return w[x] < w[y]
    return o[x] < o[y]

def pick(w: list[int], o: list[int], active: list[int]) -> int:
    """Find the smallest active node.

    w: weights.
    o: orders.
    active: active node ids.
    returns: the id of the smallest.
    """
    var best = active[0]
    for k in range(1, len(active)):
        if less(w, o, active[k], best):
            best = active[k]
    return best

def code_lengths(counts: list[int]) -> list[int]:
    """Huffman code lengths per byte value.

    counts: occurrences per byte.
    returns: 256 lengths, 0 for absent.
    """
    var lens = [0 for _ in range(256)]
    var syms: list[int] = []
    for b in range(256):
        if counts[b] > 0:
            syms.append(b)
    if len(syms) == 0:
        return lens
    if len(syms) == 1:
        lens[syms[0]] = 1
        return lens
    var w: list[int] = []
    var o: list[int] = []
    var lc: list[int] = []
    var rc: list[int] = []
    var active: list[int] = []
    for k in range(len(syms)):
        w.append(counts[syms[k]])
        o.append(syms[k])
        lc.append(-1)
        rc.append(-1)
        active.append(k)
    m = len(syms)
    var created = 0
    while len(active) > 1:
        a = pick(w, o, active)
        active = [x for x in active if x != a]
        b = pick(w, o, active)
        active = [x for x in active if x != b]
        id = len(w)
        w.append(w[a] + w[b])
        o.append(256 + created)
        created += 1
        lc.append(a)
        rc.append(b)
        active.append(id)
    var d = [0 for _ in range(len(w))]
    for id in range(len(w) - 1, m - 1, -1):
        d[lc[id]] = d[id] + 1
        d[rc[id]] = d[id] + 1
    for k in range(m):
        lens[syms[k]] = d[k]
    return lens

def canon(pairs: list[(int, int)]) -> list[int]:
    """Canonical codes for sorted (length, symbol) pairs.

    pairs: sorted by length then symbol.
    returns: the code values in the same order.
    """
    var codes: list[int] = []
    var code = 0
    var prev = 0
    for k in range(len(pairs)):
        ln = pairs[k][0]
        if k > 0:
            code = (code + 1) << (ln - prev)
        codes.append(code)
        prev = ln
    return codes

def binstr(code: int, ln: int) -> str:
    """Write a code in binary.

    code: the value.
    ln: the width.
    returns: the bit string.
    """
    var s = ""
    for k in range(ln - 1, -1, -1):
        s += ("1" if ((code >> k) & 1) == 1 else "0")
    return s

def do_encode(lines: list[str], start: int, k: int):
    """Encode K text lines and print the result.

    lines: all lines.
    start: index of the first text line.
    k: number of text lines.
    """
    var counts = [0 for _ in range(256)]
    for i in range(start, start + k):
        for c in lines[i]:
            counts[int(c)] += 1
        counts[10] += 1
    lens = code_lengths(counts)
    var pairs: list[(int, int)] = []
    for b in range(256):
        if lens[b] > 0:
            pairs.append((lens[b], b))
    pairs.sort()
    codes = canon(pairs)
    var strs = [""  for _ in range(256)]
    print(f"symbols {len(pairs)}")
    for j in range(len(pairs)):
        s = binstr(codes[j], pairs[j][0])
        strs[pairs[j][1]] = s
        print(f"{pairs[j][1]} {pairs[j][0]} {s}")
    var bits = ""
    for i in range(start, start + k):
        for c in lines[i]:
            bits += strs[int(c)]
        bits += strs[10]
    nbits = len(bits)
    if nbits == 0:
        print("bits 0")
        print("data -")
        return
    var padded = bits
    while len(padded) % 4 != 0:
        padded += "0"
    digits = "0123456789abcdef"
    var hex = ""
    for g in range(0, len(padded), 4):
        var v = 0
        for t in range(4):
            v = v * 2 + (1 if padded[g + t] == '1' else 0)
        hex += str(digits[v])
    print(f"bits {nbits}")
    print(f"data {hex}")

def hexval(c: char) -> int:
    """Value of a hex digit.

    c: the digit.
    returns: 0..15.
    """
    if c >= '0' and c <= '9':
        return int(c) - 48
    return int(c) - 87

def do_decode(syms: list[int], lens: list[int], n: int, data: str) -> str:
    """Run the DECODE checks and decode.

    syms: symbol values in input order.
    lens: their lengths.
    n: the bit count.
    data: hex text or `-`.
    returns: the output line.
    """
    var seen: set[int] = set()
    for s in syms:
        if s in seen:
            return f"error: duplicate symbol {s}"
        seen.add(s)
    var total = 0
    for l in lens:
        total += 1 << (32 - l)
    if total > (1 << 32):
        return "error: oversubscribed code"
    hex = "" if data == "-" else data
    if len(hex) != (n + 3) / 4:
        return "error: bit count mismatch"
    var bits: list[int] = []
    for c in hex:
        v = hexval(c)
        for t in range(4):
            bits.append((v >> (3 - t)) & 1)
    for p in range(n, len(bits)):
        if bits[p] == 1:
            return "error: nonzero padding"
    var pairs: list[(int, int)] = []
    for k in range(len(syms)):
        pairs.append((lens[k], syms[k]))
    pairs.sort()
    codes = canon(pairs)
    var table: dict[int, int] = {}
    var prefixes: set[int] = set()
    for k in range(len(pairs)):
        ln = pairs[k][0]
        table.set((ln << 33) | codes[k], pairs[k][1])
        for q in range(1, ln + 1):
            prefixes.add((q << 33) | (codes[k] >> (ln - q)))
    var out = ""
    var acc = 0
    var al = 0
    for p in range(n):
        acc = acc * 2 + bits[p]
        al += 1
        key = (al << 33) | acc
        match table.get(key):
            case Some(sym):
                if sym == 92:
                    out += "\\\\"
                elif sym == 34:
                    out += "\\\""
                elif sym == 10:
                    out += "\\n"
                else:
                    out += str(char(sym))
                acc = 0
                al = 0
            case None:
                if key not in prefixes:
                    return f"error: invalid code at bit {p}"
    if al > 0:
        return "error: truncated code"
    return f"text \"{out}\""

def main() throws IoError:
    """Process all jobs on stdin.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    n = len(lines)
    var i = 0
    var failed = false
    while i < n:
        line = lines[i]
        if line == "DECODE":
            k = pair_num(line_at(lines, i + 1), "symbols", i + 1)
            var syms: list[int] = []
            var lens: list[int] = []
            for j in range(k):
                idx = i + 2 + j
                parts = line_at(lines, idx).split(" ")
                if len(parts) != 2:
                    bad(idx + 1)
                s = num(parts[0])
                l = num(parts[1])
                if not (s == 10 or (s >= 32 and s <= 126)):
                    bad(idx + 1)
                if l < 1 or l > 32:
                    bad(idx + 1)
                syms.append(s)
                lens.append(l)
            bidx = i + 2 + k
            nb = pair_num(line_at(lines, bidx), "bits", bidx)
            didx = bidx + 1
            dl = line_at(lines, didx)
            if not dl.starts_with("data "):
                bad(didx + 1)
            data = dl[5:]
            if data == "":
                bad(didx + 1)
            if data != "-":
                for c in data:
                    if not ((c >= '0' and c <= '9') or (c >= 'a' and c <= 'f')):
                        bad(didx + 1)
            res = do_decode(syms, lens, nb, data)
            if res.starts_with("error"):
                failed = true
            print(res)
            i = didx + 1
        else:
            parts = line.split(" ")
            if len(parts) != 2 or parts[0] != "ENCODE":
                bad(i + 1)
            k = num(parts[1])
            if k < 0:
                bad(i + 1)
            if i + 1 + k > n:
                bad(n + 1)
            do_encode(lines, i + 1, k)
            i = i + 1 + k
    if failed:
        exit(1)
```