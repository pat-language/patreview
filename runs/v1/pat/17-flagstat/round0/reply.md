```pat
"""SAM flag statistics."""

def is_digits(s: str) -> bool:
    """Tell whether a string is non-empty and all decimal digits.

    s: the text.
    returns: true when s is made of digits only.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def num(s: str, hi: int) -> int:
    """Parse a digits-only field within a bound.

    s: the field.
    hi: the largest allowed value.
    returns: the value, or -1 when invalid.
    """
    if not is_digits(s):
        return -1
    match s.parse_int():
        case Some(v):
            if v > hi:
                return -1
            return v
        case None:
            return -1

def main():
    """Read SAM-like records from stdin and print flag statistics."""
    var text = read_file("/dev/stdin").unwrap()
    var total = 0
    var mapped = 0
    var primary = 0
    var paired = 0
    var proper = 0
    var read1 = 0
    var read2 = 0
    var secondary = 0
    var supp = 0
    var dup = 0
    var mq30 = 0
    var bad = 0
    for line in text.split("\n"):
        if len(line) == 0 or line.starts_with("@"):
            continue
        var f = line.split("\t")
        if len(f) < 11:
            bad += 1
            continue
        var flag = num(f[1], 4095)
        var mq = num(f[4], 255)
        if flag < 0 or mq < 0:
            bad += 1
            continue
        total += 1
        var is_mapped = (flag & 4) == 0
        if is_mapped:
            mapped += 1
            if mq >= 30:
                mq30 += 1
        if (flag & 2308) == 0:
            primary += 1
        if (flag & 1) != 0:
            paired += 1
        if (flag & 2) != 0:
            proper += 1
        if (flag & 64) != 0:
            read1 += 1
        if (flag & 128) != 0:
            read2 += 1
        if (flag & 256) != 0:
            secondary += 1
        if (flag & 2048) != 0:
            supp += 1
        if (flag & 1024) != 0:
            dup += 1
    print(f"total\t{total}")
    print(f"mapped\t{mapped}")
    if total == 0:
        print("mapped_pct\tNA")
    else:
        var v = round(10000.0 * float(mapped) / float(total))
        var whole = v / 100
        var frac = v % 100
        var fs = f"{frac}"
        if frac < 10:
            fs = f"0{frac}"
        print(f"mapped_pct\t{whole}.{fs}")
    print(f"primary_mapped\t{primary}")
    print(f"paired\t{paired}")
    print(f"proper_pair\t{proper}")
    print(f"read1\t{read1}")
    print(f"read2\t{read2}")
    print(f"secondary\t{secondary}")
    print(f"supplementary\t{supp}")
    print(f"duplicate\t{dup}")
    print(f"mapq30\t{mq30}")
    print(f"malformed\t{bad}")
```