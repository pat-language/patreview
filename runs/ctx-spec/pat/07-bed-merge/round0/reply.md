```pat
"""Merge BED intervals per chromosome."""

def is_num(s: str) -> bool:
    """Tell whether a string is a non-empty run of decimal digits.

    s: the text to test.
    returns: true when every character is a digit and s is not empty.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def main():
    """Read BED lines from stdin, merge, and print."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var rows: list[tuple[str, int, int]] = []
    var bad = 0
    for line in text.split("\n"):
        if len(line) == 0 or line.starts_with("#"):
            continue
        var f = line.split("\t")
        if len(f) != 3:
            bad += 1
            continue
        if len(f[0]) == 0 or f[0].contains(" "):
            bad += 1
            continue
        if not is_num(f[1]) or not is_num(f[2]):
            bad += 1
            continue
        var a = f[1].parse_int()
        var b = f[2].parse_int()
        if a.is_none() or b.is_none():
            bad += 1
            continue
        var s = a.unwrap()
        var e = b.unwrap()
        if s > e:
            bad += 1
            continue
        rows.append((f[0], s, e))
    rows.sort()
    var have = false
    var cc = ""
    var cs = 0
    var ce = 0
    var n = 0
    for c, s, e in rows:
        if have and c == cc and s <= ce:
            if e > ce:
                ce = e
            n += 1
        else:
            if have:
                print(f"{cc}\t{cs}\t{ce}\t{n}")
            have = true
            cc = c
            cs = s
            ce = e
            n = 1
    if have:
        print(f"{cc}\t{cs}\t{ce}\t{n}")
    print(f"invalid {bad}")
```