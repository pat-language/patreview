```pat
"""Merge BED intervals per chromosome."""

def is_num(s: str) -> bool:
    """Tell whether a string is a non-empty run of decimal digits.

    s: the text.
    returns: true when all characters are digits.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def main():
    """Read BED lines from stdin, merge intervals per chromosome, print them."""
    text = read_file("/dev/stdin").unwrap()
    var idx: dict[str, int] = {}
    var groups: list[list[tuple[int, int]]] = []
    var invalid = 0
    for line in text.split("\n"):
        if len(line) == 0 or line[0] == '#':
            continue
        parts = line.split("\t")
        if len(parts) != 3:
            invalid += 1
            continue
        chrom = parts[0]
        if len(chrom) == 0 or chrom.contains(" ") or not is_num(parts[1]) or not is_num(parts[2]):
            invalid += 1
            continue
        s = parts[1].parse_int()
        e = parts[2].parse_int()
        if s.is_none() or e.is_none():
            invalid += 1
            continue
        sv = s.unwrap()
        ev = e.unwrap()
        if sv > ev:
            invalid += 1
            continue
        if not idx.contains(chrom):
            idx.set(chrom, len(groups))
            groups.append([])
        i = idx.get(chrom).unwrap()
        groups[i].append((sv, ev))
    var names = sorted(idx.keys())
    for name in names:
        i = idx.get(name).unwrap()
        groups[i].sort()
        var started = false
        var cs = 0
        var ce = 0
        var n = 0
        for p in groups[i]:
            if started and p[0] <= ce:
                if p[1] > ce:
                    ce = p[1]
                n += 1
            else:
                if started:
                    print(f"{name}\t{cs}\t{ce}\t{n}")
                started = true
                cs = p[0]
                ce = p[1]
                n = 1
        if started:
            print(f"{name}\t{cs}\t{ce}\t{n}")
    print(f"invalid {invalid}")
```