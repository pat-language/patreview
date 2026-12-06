```pat
"""Merge BED intervals per chromosome and report invalid lines."""

def all_digits(s: str) -> bool:
    """Check that a string is a non-empty run of decimal digits.

    s: the text.
    returns: true when every char is a digit and s is not empty.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def main() throws IoError:
    """Read intervals from stdin, merge them, print the result.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var recs: list[(str, int, int)] = []
    var invalid = 0
    for i, line in enumerate(lines, 1):
        if line == "" or line[0] == '#':
            continue
        f = line.split("\t")
        var ok = false
        if len(f) == 3 and f[0] != "" and not f[0].contains(" "):
            if all_digits(f[1]) and all_digits(f[2]):
                a = f[1].parse_int()
                b = f[2].parse_int()
                if a.is_some() and b.is_some():
                    if a.unwrap() <= b.unwrap():
                        recs.append((f[0], a.unwrap(), b.unwrap()))
                        ok = true
        if not ok:
            eprint(f"line {i}: invalid")
            invalid += 1
    recs.sort()
    var have = false
    var cc = ""
    var cs = 0
    var ce = 0
    var n = 0
    for t in recs:
        if have and t[0] == cc and t[1] <= ce:
            if t[2] > ce:
                ce = t[2]
            n += 1
        else:
            if have:
                print(f"{cc}\t{cs}\t{ce}\t{n}")
            cc = t[0]
            cs = t[1]
            ce = t[2]
            n = 1
            have = true
    if have:
        print(f"{cc}\t{cs}\t{ce}\t{n}")
    print(f"invalid {invalid}")
```