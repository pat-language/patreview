import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit
import subprocess

rng = random.Random(1717)
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref.py")
PRINTABLE = "".join(chr(c) for c in range(32, 127))


def enc(lines):
    return f"ENCODE {len(lines)}\n" + "".join(l + "\n" for l in lines)


def dec(table, nbits, hexs):
    return ("DECODE\n" + f"symbols {len(table)}\n" + "".join(f"{s} {n}\n" for s, n in table)
            + f"bits {nbits}\n" + f"data {hexs or '-'}\n")


def encoded(lines):
    """The reference's ENCODE output for lines, as (table [(symbol, length)], bit count, hex)."""
    out = subprocess.run([sys.executable, REF], input=enc(lines).encode(), capture_output=True).stdout.decode().split("\n")
    k = int(out[0].split()[1])
    table = [tuple(int(x) for x in l.split()[:2]) for l in out[1:1 + k]]
    return table, int(out[1 + k].split()[1]), out[2 + k].split()[1].replace("-", "")


def text(nlines, alphabet, maxlen, skew=1.0):
    weights = [skew ** i for i in range(len(alphabet))]
    return ["".join(rng.choices(alphabet, weights, k=rng.randint(0, maxlen))) for _ in range(nlines)]


def roundtrip(lines, shuffle=True, corrupt=False):
    table, nbits, hexs = encoded(lines)
    if shuffle:
        rng.shuffle(table)
    if corrupt:
        r = rng.randrange(6)
        if r == 0 and table:
            table.append(rng.choice(table))
        elif r == 1 and len(table) > 1:
            i = rng.randrange(len(table))
            table[i] = (table[i][0], max(1, table[i][1] - 1))
        elif r == 2:
            nbits += rng.choice([4, -4, 5])
            nbits = max(nbits, 0)
        elif r == 3 and hexs:
            hexs = hexs[:-1] + "f"
        elif r == 4 and len(table) > 1:
            table.pop(rng.randrange(len(table)))
        else:
            nbits = max(0, nbits - 1)
            hexs = hexs[:(nbits + 3) // 4]
            if nbits % 4:
                last = int(hexs[-1], 16) & (0xF << (4 - nbits % 4)) & 0xF
                hexs = hexs[:-1] + "0123456789abcdef"[last]
    return dec(table, nbits, hexs)


hand_encode = (
    enc([])
    + enc(["abracadabra"])
    + enc(["", "", ""])
    + enc(["abcdefg"])
    + enc(["aabbccdd"])
    + enc(["aaaabbbbccddef"])
    + enc(['say "hi" \\ bye', "  two  spaces"])
    + enc(["mississippi river", "missouri"])
)
hand_decode = (
    dec([(98, 2), (97, 1), (10, 2)], 6, "6c")
    + dec([], 0, "")
    + dec([(120, 1)], 3, "0")
    + dec([(34, 2), (92, 2), (10, 3), (32, 3)], 10, "2b0")
    + dec([(65, 1), (66, 2)], 5, "50")
    + dec([(67, 32), (68, 1), (69, 32)], 33, "800000000")
    + dec([(97, 2), (98, 2), (99, 2)], 6, "1a")
)
hand_errors = (
    dec([(97, 1), (98, 1), (97, 2)], 1, "0")
    + dec([(97, 1), (98, 2), (99, 2), (100, 2)], 1, "0")
    + dec([(97, 1), (97, 1), (98, 1), (99, 1)], 1, "0")
    + dec([(97, 1), (98, 1), (99, 1)], 0, "")
    + dec([(97, 1), (98, 1)], 4, "")
    + dec([(97, 1), (98, 1)], 4, "00")
    + dec([(97, 1), (98, 1)], 0, "0")
    + dec([(97, 1), (98, 1)], 3, "2")
    + dec([(97, 1), (98, 1)], 3, "f")
    + dec([(97, 1), (98, 2)], 4, "6")
    + dec([], 1, "0")
    + dec([(97, 2), (98, 2), (99, 2)], 8, "1b")
    + dec([(97, 1), (98, 3)], 4, "8")
    + dec([(97, 1), (98, 2), (99, 2)], 5, "c8")
    + dec([(97, 1), (98, 1)], 2, "4")
)
hand_ok_end = dec([(97, 1), (98, 1)], 2, "4") + enc(["ok"])

MALFORMED = [
    "encode 1\nx\n",
    "ENCODE 01\nx\n",
    "ENCODE\n",
    "DECODE \nsymbols 0\nbits 0\ndata -\n",
    "DECODE\nsymbols -1\nbits 0\ndata -\n",
    "DECODE\nsymbols 1\n97  1\nbits 1\ndata 0\n",
    "DECODE\nsymbols 1\n9 1\nbits 1\ndata 0\n",
    "DECODE\nsymbols 1\n97 0\nbits 1\ndata 0\n",
    "DECODE\nsymbols 1\n97 33\nbits 1\ndata 0\n",
    "DECODE\nsymbols 1\n127 3\nbits 1\ndata 0\n",
    "DECODE\nsymbols 1\n97 1\nbits 4\ndata A\n",
    "DECODE\nsymbols 1\n97 1\nbits 1 2\ndata 0\n",
    "DECODE\nsymbols 2\n97 1\nbits 1\ndata 0\n",
    "DECODE\nsymbols 1\n97 1\nbits 1\ndata 0\n\n",
    "DECODE\nsymbols 1\n97 1\nbits 01\ndata 0\n",
    "DECODE\nsymbols 1\n97 1\nbits 1\ndata\n",
]

big_lines = text(3000, PRINTABLE, 60, 0.93)
fib = []
a, b = 1, 1
for ch in "zyxwvutsrqponmlkjihgfedcba"[:22]:
    fib.append(ch * a)
    a, b = b, a + b
big_skew = ["".join(rng.sample("".join(fib), len("".join(fib))))[i:i + 80] for i in range(0, 46000, 80)]

mixed = ""
for _ in range(60):
    r = rng.random()
    lines = text(rng.randint(0, 6), rng.choice(["ab", "abc \"\\", "hello world", PRINTABLE]), 30, rng.choice([1.0, 0.8, 0.5]))
    if r < 0.35:
        mixed += enc(lines)
    elif r < 0.75:
        mixed += roundtrip(lines)
    else:
        mixed += roundtrip(lines, corrupt=True)

tests = [
    "",
    hand_encode,
    hand_decode,
    hand_errors + hand_ok_end,
    hand_decode + MALFORMED[6],
    enc(["x"]) + "DECODE\nsymbols 3\n97 1\n98 2\n",
    mixed,
    enc(big_lines) + enc(big_skew),
    roundtrip(big_lines) + roundtrip(big_skew) + roundtrip(big_lines, corrupt=True),
    "".join(rng.choice([enc(text(2, "abcde", 10)), roundtrip(text(3, "xyz \"", 12))]) for _ in range(20))
    + rng.choice(MALFORMED[:6] + MALFORMED[7:]) + enc(["never"]),
]
emit(__file__, tests)
