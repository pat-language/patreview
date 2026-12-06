```pat
"""Merge overlapping or touching BED intervals per chromosome."""

def is_num(s: str) -> bool:
    """Tell whether a string is a non-empty run of decimal digits.

    s: the text.
    returns: true if all characters are digits.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def main() throws IoError:
    """Read BED lines from stdin and print merged intervals.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var recs: list[(str, int, int)] = []
    var invalid = 0
    for line in lines:
        if line == "" or line[0] == '#':
            continue
        var ok = false
        parts = line.split("\t")
        if len(parts) == 3 and parts[0] != "" and not (" " in parts[0]) and is_num(parts[1]) and is_num(parts[2]):
            s = parts[1].parse_int().unwrap_or(-1)
            e = parts[2].parse_int().unwrap_or(-1)
            if s >= 0 and e >= s:
                recs.append((parts[0], s, e))
                ok = true
        if not ok:
            invalid += 1
            eprint("invalid line")
    recs.sort()
    tab = "\t"
    var started = false
    var cc = ""
    var cs = 0
    var ce = 0
    var n = 0
    for r in recs:
        if started and r[0] == cc and r[1] <= ce:
            ce = max(ce, r[2])
            n += 1
        else:
            if started:
                print(f"{cc}{tab}{cs}{tab}{ce}{tab}{n}")
            cc = r[0]
            cs = r[1]
            ce = r[2]
            n = 1
            started = true
    if started:
        print(f"{cc}{tab}{cs}{tab}{ce}{tab}{n}")
    print(f"invalid {invalid}")
```