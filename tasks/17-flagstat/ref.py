import re
import sys

DIG = re.compile(r"[0-9]+")
NAMES = ["total", "mapped", "mapped_pct", "primary_mapped", "paired", "proper_pair", "read1",
         "read2", "secondary", "supplementary", "duplicate", "mapq30", "malformed"]


def main():
    c = dict.fromkeys(NAMES, 0)
    for line in sys.stdin.read().split("\n"):
        if line == "" or line.startswith("@"):
            continue
        f = line.split("\t")
        if not (len(f) >= 11 and DIG.fullmatch(f[1]) and int(f[1]) <= 4095
                and DIG.fullmatch(f[4]) and int(f[4]) <= 255):
            c["malformed"] += 1
            continue
        flag, mapq = int(f[1]), int(f[4])
        c["total"] += 1
        mapped = not flag & 0x4
        c["mapped"] += mapped
        c["primary_mapped"] += mapped and not flag & 0x900
        c["paired"] += bool(flag & 0x1)
        c["proper_pair"] += bool(flag & 0x2)
        c["read1"] += bool(flag & 0x40)
        c["read2"] += bool(flag & 0x80)
        c["secondary"] += bool(flag & 0x100)
        c["supplementary"] += bool(flag & 0x800)
        c["duplicate"] += bool(flag & 0x400)
        c["mapq30"] += mapped and mapq >= 30
    c["mapped_pct"] = f"{100 * c['mapped'] / c['total']:.2f}" if c["total"] else "NA"
    sys.stdout.write("".join(f"{n}\t{int(c[n]) if n != 'mapped_pct' else c[n]}\n" for n in NAMES))


main()
