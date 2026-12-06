```python
import sys

def main():
    data = sys.stdin.buffer.read().decode('ascii', errors='replace')
    lines = data.split('\n')
    total = mapped = primary = paired = proper = r1 = r2 = sec = sup = dup = q30 = bad = 0
    for line in lines:
        if line == '' or line.startswith('@'):
            continue
        f = line.split('\t')
        if len(f) < 11:
            bad += 1
            continue
        fl, mq = f[1], f[4]
        if not (fl.isascii() and fl.isdigit() and mq.isascii() and mq.isdigit()):
            bad += 1
            continue
        flag = int(fl)
        mapq = int(mq)
        if flag > 4095 or mapq > 255:
            bad += 1
            continue
        total += 1
        um = flag & 4
        if not um:
            mapped += 1
            if mapq >= 30:
                q30 += 1
            if not (flag & 0x100) and not (flag & 0x800):
                primary += 1
        if flag & 1: paired += 1
        if flag & 2: proper += 1
        if flag & 0x40: r1 += 1
        if flag & 0x80: r2 += 1
        if flag & 0x100: sec += 1
        if flag & 0x800: sup += 1
        if flag & 0x400: dup += 1
    pct = "NA" if total == 0 else "%.2f" % (100 * mapped / total)
    out = [
        ("total", total), ("mapped", mapped), ("mapped_pct", pct),
        ("primary_mapped", primary), ("paired", paired), ("proper_pair", proper),
        ("read1", r1), ("read2", r2), ("secondary", sec), ("supplementary", sup),
        ("duplicate", dup), ("mapq30", q30), ("malformed", bad),
    ]
    sys.stdout.write("".join("%s\t%s\n" % kv for kv in out))

main()
```