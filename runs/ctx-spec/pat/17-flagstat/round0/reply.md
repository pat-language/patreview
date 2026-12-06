```pat
"""SAM flag statistics."""

def is_digits(s: str) -> bool:
    """Tell whether a string is non-empty and all decimal digits.

    s: the text.
    returns: true when every character is 0-9.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def main():
    """Read SAM-like records from stdin and print flag statistics."""
    var text = read_file("/dev/stdin").unwrap_or("")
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
    var mapq30 = 0
    var bad = 0
    for line in text.split("\n"):
        if len(line) == 0 or line.starts_with("@"):
            continue
        var f = line.split("\t")
        if len(f) < 11:
            bad += 1
            continue
        if not is_digits(f[1]) or not is_digits(f[4]):
            bad += 1
            continue
        var flag = f[1].parse_int().unwrap_or(-1)
        var mq = f[4].parse_int().unwrap_or(-1)
        if flag < 0 or flag > 4095 or mq < 0 or mq > 255:
            bad += 1
            continue
        total += 1
        var is_mapped = (flag & 4) == 0
        if is_mapped:
            mapped += 1
            if mq >= 30:
                mapq30 += 1
            if (flag & 256) == 0 and (flag & 2048) == 0:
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
        var pct = 100.0 * float(mapped) / float(total)
        print(f"mapped_pct\t{pct:.2f}")
    print(f"primary_mapped\t{primary}")
    print(f"paired\t{paired}")
    print(f"proper_pair\t{proper}")
    print(f"read1\t{read1}")
    print(f"read2\t{read2}")
    print(f"secondary\t{secondary}")
    print(f"supplementary\t{supp}")
    print(f"duplicate\t{dup}")
    print(f"mapq30\t{mapq30}")
    print(f"malformed\t{bad}")
```