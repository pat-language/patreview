import heapq
import re
import sys

NUM = r"(0|[1-9][0-9]{0,8})"
SYMBOLS_LINE = re.compile(rf"symbols {NUM}")
SYM_LINE = re.compile(rf"{NUM} {NUM}")
BITS_LINE = re.compile(rf"bits {NUM}")
DATA_LINE = re.compile(r"data (-|[0-9a-f]+)")
HEADER = re.compile(rf"ENCODE {NUM}|DECODE")


class Malformed(Exception):
    pass


class Invalid(Exception):
    pass


def printable(sym):
    return sym == 10 or 32 <= sym <= 126


def code_lengths(data):
    """Huffman code length of each byte of data: merge the two smallest (weight, order) nodes."""
    counts = {}
    for b in data:
        counts[b] = counts.get(b, 0) + 1
    if len(counts) == 1:
        return {b: 1 for b in counts}
    heap = [(w, sym, [sym]) for sym, w in counts.items()]
    heapq.heapify(heap)
    depth = {sym: 0 for sym in counts}
    created = 0
    while len(heap) > 1:
        w0, _, leaves0 = heapq.heappop(heap)
        w1, _, leaves1 = heapq.heappop(heap)
        for sym in leaves0 + leaves1:
            depth[sym] += 1
        heapq.heappush(heap, (w0 + w1, 256 + created, leaves0 + leaves1))
        created += 1
    return depth


def canonical(lengths):
    """Canonical codes as bit strings, from {symbol: length}, in (length, symbol) order."""
    codes = []
    code, prev = -1, 0
    for sym, n in sorted(lengths.items(), key=lambda kv: (kv[1], kv[0])):
        code = (code + 1) << (n - prev)
        prev = n
        codes.append((sym, n, format(code, "b").zfill(n)))
    return codes


def encode(data):
    codes = canonical(code_lengths(data))
    table = {sym: bits for sym, _, bits in codes}
    stream = "".join(table[b] for b in data)
    out = [f"symbols {len(codes)}"]
    out += [f"{sym} {n} {bits}" for sym, n, bits in codes]
    out.append(f"bits {len(stream)}")
    padded = stream + "0" * (-len(stream) % 4)
    hexs = "".join("0123456789abcdef"[int(padded[i:i + 4], 2)] for i in range(0, len(padded), 4))
    out.append(f"data {hexs or '-'}")
    return out


def decode(table, nbits, hexs):
    seen = set()
    for sym, _ in table:
        if sym in seen:
            raise Invalid(f"duplicate symbol {sym}")
        seen.add(sym)
    if sum(1 << (32 - n) for _, n in table) > 1 << 32:
        raise Invalid("oversubscribed code")
    if len(hexs) != (nbits + 3) // 4:
        raise Invalid("bit count mismatch")
    bits = "".join(format(int(h, 16), "04b") for h in hexs)
    if "1" in bits[nbits:]:
        raise Invalid("nonzero padding")
    codes = {c: sym for sym, _, c in canonical(dict(table))}
    prefixes = {c[:i] for c in codes for i in range(1, len(c) + 1)}
    out, cur = [], ""
    for pos in range(nbits):
        cur += bits[pos]
        if cur not in prefixes:
            raise Invalid(f"invalid code at bit {pos}")
        if cur in codes:
            out.append(codes[cur])
            cur = ""
    if cur:
        raise Invalid("truncated code")
    return out


def quote(syms):
    esc = {10: "\\n", 34: '\\"', 92: "\\\\"}
    return '"' + "".join(esc.get(s, chr(s)) for s in syms) + '"'


class Reader:
    """Lines of the input, read one at a time; the line number of a missing line is one past the last."""

    def __init__(self, lines):
        self.lines, self.pos = lines, 0

    def more(self):
        return self.pos < len(self.lines)

    def take(self, pattern=None):
        if self.pos >= len(self.lines):
            raise Malformed(self.pos + 1)
        line = self.lines[self.pos]
        self.pos += 1
        if pattern is None:
            return line
        m = pattern.fullmatch(line)
        if not m:
            raise Malformed(self.pos)
        return m


def decode_job(rd):
    """Read a DECODE job (its header already read): ([(symbol, length)], bit count, hex digits)."""
    k = int(rd.take(SYMBOLS_LINE).group(1))
    table = []
    for _ in range(k):
        m = rd.take(SYM_LINE)
        sym, n = int(m.group(1)), int(m.group(2))
        if not printable(sym) or not 1 <= n <= 32:
            raise Malformed(rd.pos)
        table.append((sym, n))
    nbits = int(rd.take(BITS_LINE).group(1))
    hexs = rd.take(DATA_LINE).group(1)
    return table, nbits, "" if hexs == "-" else hexs


def main():
    lines = sys.stdin.read().split("\n")
    if lines[-1] == "":
        lines.pop()
    rd = Reader(lines)
    out = []
    code = 0
    try:
        while rd.more():
            m = rd.take(HEADER)
            if m.group(1) is not None:
                text = [rd.take() for _ in range(int(m.group(1)))]
                out += encode([ord(c) for line in text for c in line + "\n"])
                continue
            job = decode_job(rd)
            try:
                out.append("text " + quote(decode(*job)))
            except Invalid as e:
                out.append(f"error: {e}")
                code = 1
    except Malformed as e:
        out.append(f"error: malformed line {e.args[0]}")
        code = 2
    sys.stdout.write("".join(l + "\n" for l in out))
    return code


sys.exit(main())
