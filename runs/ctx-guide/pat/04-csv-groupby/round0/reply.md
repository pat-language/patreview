```pat
"""Group a two-column CSV by key and print count, mean and median."""

def valid_key(s: str) -> bool:
    """Check that a key is non-empty and uses only A-Z a-z 0-9 _.

    s: the key.
    returns: true when valid.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def parse_value(s: str) -> Option[int]:
    """Parse an optional minus followed by 1 to 9 digits.

    s: the value text.
    returns: the number, or None when malformed.
    """
    var start = 0
    if len(s) > 0 and s[0] == '-':
        start = 1
    digits = len(s) - start
    if digits < 1 or digits > 9:
        return None
    var v = 0
    for i in range(start, len(s)):
        c = s[i]
        if c < '0' or c > '9':
            return None
        v = v * 10 + int(c) - 48
    if start == 1:
        return Some(-v)
    return Some(v)

def main() throws IoError:
    """Read stdin and print per-key statistics.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var d: dict[str, list[int]] = {}
    var skipped = 0
    for i in range(1, len(lines)):
        line = lines[i]
        if line == "":
            continue
        parts = line.split(",")
        if len(parts) != 2 or not valid_key(parts[0]):
            eprint(f"malformed line {i + 1}: {line}")
            skipped += 1
            continue
        match parse_value(parts[1]):
            case Some(v):
                key = parts[0]
                if key not in d:
                    d.set(key, [])
                d[key].append(v)
            case None:
                eprint(f"malformed line {i + 1}: {line}")
                skipped += 1
    keys = sorted(d.keys())
    for k in keys:
        var vals = d[k].clone()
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
        print(f"{k}\t{n}\t{mean:.2f}\t{med:.2f}")
    print(f"skipped {skipped}")
```