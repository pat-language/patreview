```python
import sys

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    total = mapped = primary = paired = proper = r1 = r2 = sec = sup = dup = mq30 = bad = 0
    for line in lines:
        if line == '' or line.startswith('@'):
            continue
        f = line.split('\t')
        ok = False
        if len(f) >= 11:
            a, b = f[1], f[4]
            if (a.isascii() and a.isdigit() and b.isascii() and b.isdigit()):
                flag = int(a)
                mq = int(b)
                if flag <= 4095 and mq <= 255:
                    ok = True
        if not ok:
            bad += 1
            continue
        total += 1
        um = flag & 4
        if not um:
            mapped += 1
            if mq >= 30:
                mq30 += 1
        if not (flag & (4 | 256 | 2048)):
            primary += 1
        if flag & 1:
            paired += 1
        if flag & 2:
            proper += 1
        if flag & 0x40:
            r1 += 1
        if flag & 0x80:
            r2 += 1
        if flag & 0x100:
            sec += 1
        if flag & 0x800:
            sup += 1
        if flag & 0x400:
            dup += 1
    pct = "NA" if total == 0 else "%.2f" % (100 * mapped / total)
    out = [
        ("total", total), ("mapped", mapped), ("mapped_pct", pct),
        ("primary_mapped", primary), ("paired", paired),
        ("proper_pair", proper), ("read1", r1), ("read2", r2),
        ("secondary", sec), ("supplementary", sup), ("duplicate", dup),
        ("mapq30", mq30), ("malformed", bad),
    ]
    sys.stdout.write("".join("%s\t%s\n" % kv for kv in out))

main()
```