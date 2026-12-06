```pat
"""SAM flag statistics."""

def digits(s: str) -> bool:
    """Tell whether a string is non-empty and all decimal digits.

    s: the text.
    returns: true when every character is a digit.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def main():
    """Read SAM-like records from stdin and print flag statistics."""
    var f = open("/dev/stdin", "r").unwrap()
    var text = f.read().unwrap_or("")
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
    var malformed = 0
    for line in text.split("\n"):
        if len(line) == 0 or line.starts_with("@"):
            continue
        var fields = line.split("\t")
        if len(fields) < 11 or not digits(fields[1]) or not digits(fields[4]):
            malformed += 1
            continue
        var flag = fields[1].parse_int().unwrap_or(-1)
        var mq = fields[4].parse_int().unwrap_or(-1)
        if flag < 0 or flag > 4095 or mq < 0 or mq > 255:
            malformed += 1
            continue
        total += 1
        var um = (flag & 4) != 0
        if not um:
            mapped += 1
            if mq >= 30:
                mapq30 += 1
            if (flag & 0x100) == 0 and (flag & 0x800) == 0:
                primary += 1
        if (flag & 1) != 0:
            paired += 1
        if (flag & 2) != 0:
            proper += 1
        if (flag & 0x40) != 0:
            read1 += 1
        if (flag & 0x80) != 0:
            read2 += 1
        if (flag & 0x100) != 0:
            secondary += 1
        if (flag & 0x800) != 0:
            supp += 1
        if (flag & 0x400) != 0:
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
    print(f"malformed\t{malformed}")
```