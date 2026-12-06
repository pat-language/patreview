```pat
"""Count SAM alignment categories from FLAG and MAPQ columns on stdin."""

def parse_digits(text: str) -> int:
    """Parse a decimal digits-only field.

    text: the field.
    returns: its value (capped at 100000), or -1 when not digits only.
    """
    if len(text) == 0:
        return -1
    var v = 0
    for c in text:
        if c < '0' or c > '9':
            return -1
        if v < 100000:
            v = v * 10 + (int(c) - int('0'))
    return v

def main() throws IoError:
    """Read records and print the statistics.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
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
    for line in lines:
        if line == "" or line.starts_with("@"):
            continue
        f = line.split("\t")
        if len(f) < 11:
            malformed += 1
            continue
        flag = parse_digits(f[1])
        mq = parse_digits(f[4])
        if flag < 0 or flag > 4095 or mq < 0 or mq > 255:
            malformed += 1
            continue
        total += 1
        is_mapped = (flag & 4) == 0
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
    var pct = "NA"
    if total > 0:
        p = float(100 * mapped) / float(total)
        pct = f"{p:.2f}"
    print(f"total\t{total}")
    print(f"mapped\t{mapped}")
    print(f"mapped_pct\t{pct}")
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