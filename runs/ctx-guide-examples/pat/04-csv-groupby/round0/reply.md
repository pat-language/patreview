```pat
"""Group a two-column CSV by key and print count, mean and median per key."""

def valid_key(s: str) -> bool:
    """Check a key.

    s: the key text.
    returns: true when non-empty and made of A-Z a-z 0-9 _.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def valid_value(s: str) -> bool:
    """Check a value.

    s: the value text.
    returns: true when an optional minus then 1 to 9 digits.
    """
    n = len(s)
    start = 1 if n > 0 and s[0] == '-' else 0
    digits = n - start
    if digits < 1 or digits > 9:
        return false
    for c in s[start:]:
        if c < '0' or c > '9':
            return false
    return true

def main() throws IoError:
    """Read stdin and print per-key statistics.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    var groups: dict[str, list[int]] = {}
    var skipped = 0
    for i, line in enumerate(text.split("\n")):
        if i == 0:
            continue
        if line == "":
            continue
        parts = line.split(",")
        if len(parts) != 2 or not valid_key(parts[0]) or not valid_value(parts[1]):
            eprint(f"skipping malformed line {i + 1}")
            skipped += 1
            continue
        v = parts[1].parse_int().unwrap()
        key = parts[0]
        if key in groups:
            groups[key].append(v)
        else:
            groups.set(key, [v])
    tab = "\t"
    for k in sorted(groups.keys()):
        var vals = groups[k].clone()
        vals.sort()
        n = len(vals)
        var total = 0
        for v in vals:
            total += v
        mean = float(total) / float(n)
        var med = 0.0
        if n % 2 == 1:
            med = float(vals[n / 2])
        else:
            med = float(vals[n / 2 - 1] + vals[n / 2]) / 2.0
        print(f"{k}{tab}{n}{tab}{mean:.2f}{tab}{med:.2f}")
    print(f"skipped {skipped}")
```