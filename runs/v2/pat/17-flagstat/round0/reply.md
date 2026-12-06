```pat
"""SAM flag statistics."""

from std.fs import read_file

def parse_num(s: str, maxv: int) -> int:
    """Parse a digits-only decimal field.

    s: the field text.
    maxv: the largest allowed value.
    returns: the value, or -1 when invalid.
    """
    if len(s) == 0 or len(s) > 6:
        return -1
    for c in s:
        if c < '0' or c > '9':
            return -1
    var v = s.parse_int().unwrap_or(-1)
    if v > maxv:
        return -1
    return v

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
    var mq30 = 0
    var bad = 0
    for line in text.split("\n"):
        if len(line) == 0 or line.starts_with("@"):
            continue
        var f = line.split("\t")
        if len(f) < 11:
            bad += 1
            continue
        var flag = parse_num(f[1], 4095)
        var mq = parse_num(f[4], 255)
        if flag < 0 or mq < 0:
            bad += 1
            continue
        total += 1
        var um = (flag & 4) == 0
        if um:
            mapped += 1
            if mq >= 30:
                mq30 += 1
        if um and (flag & 256) == 0 and (flag & 2048) == 0:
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
        var x = round(10000.0 * float(mapped) / float(total))
        var whole = x / 100
        var frac = x % 100
        var fs = str(frac)
        if frac < 10:
            fs = "0" + fs
        pct = str(whole) + "." + fs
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
    print(f"mapq30\t{mq30}")
    print(f"malformed\t{bad}")
```