```pat
"""Merge BED intervals per chromosome."""

from std.fs import read_file

def is_digits(s: str) -> bool:
    """Tell whether a string is non-empty and all decimal digits.

    s: the text to test.
    returns: true when every character is 0-9 and s is not empty.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def main():
    """Read BED lines from stdin, merge intervals, print the result."""
    text = read_file("/dev/stdin").unwrap_or("")
    var rows: list[tuple[str, int, int]] = []
    var invalid = 0
    for line in text.split("\n"):
        if len(line) == 0 or line.starts_with("#"):
            continue
        parts = line.split("\t")
        var ok = false
        if len(parts) == 3:
            chrom = parts[0]
            if len(chrom) > 0 and not chrom.contains(" ") and is_digits(parts[1]) and is_digits(parts[2]):
                a = parts[1].parse_int()
                b = parts[2].parse_int()
                if a.is_some() and b.is_some():
                    s = a.unwrap()
                    e = b.unwrap()
                    if s <= e:
                        rows.append((chrom, s, e))
                        ok = true
        if not ok:
            eprint(f"line: invalid")
            invalid += 1
    rows.sort()
    var have = false
    var cur_c = ""
    var cur_s = 0
    var cur_e = 0
    var n = 0
    for c, s, e in rows:
        if have and c == cur_c and s <= cur_e:
            if e > cur_e:
                cur_e = e
            n += 1
        else:
            if have:
                print(f"{cur_c}\t{cur_s}\t{cur_e}\t{n}")
            have = true
            cur_c = c
            cur_s = s
            cur_e = e
            n = 1
    if have:
        print(f"{cur_c}\t{cur_s}\t{cur_e}\t{n}")
    print(f"invalid {invalid}")
```