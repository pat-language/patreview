```pat
"""Merge BED intervals per chromosome."""

def is_num(s: str) -> bool:
    """Tell whether a string is one or more decimal digits.

    s: the text.
    returns: true when every character is a digit and s is not empty.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def main():
    """Read BED lines from stdin, merge intervals, print them."""
    text = read_file("/dev/stdin").unwrap_or("")
    var items: list[tuple[str, int, int]] = []
    var invalid = 0
    for line in text.split("\n"):
        if len(line) == 0 or line.starts_with("#"):
            continue
        parts = line.split("\t")
        var ok = false
        if len(parts) == 3:
            if len(parts[0]) > 0 and not parts[0].contains(" ") and is_num(parts[1]) and is_num(parts[2]):
                a = parts[1].parse_int()
                b = parts[2].parse_int()
                if a.is_some() and b.is_some():
                    s = a.unwrap()
                    e = b.unwrap()
                    if s <= e:
                        items.append((parts[0], s, e))
                        ok = true
        if not ok:
            eprint(f"invalid line")
            invalid += 1
    items.sort()
    var have = false
    var cc = ""
    var cs = 0
    var ce = 0
    var n = 0
    for c, s, e in items:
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
    print(f"invalid {invalid}")
```