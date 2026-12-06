```pat
"""CSV group-by with mean and median."""

def valid_key(k: str) -> bool:
    """Check that a key is non-empty and made of A-Z a-z 0-9 _.

    k: the key.
    returns: true when valid.
    """
    if len(k) == 0:
        return false
    for c in k:
        var ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z')
        ok = ok or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def parse_value(v: str) -> Option[int]:
    """Parse an optional minus and 1 to 9 digits.

    v: the text.
    returns: the number, or None when malformed.
    """
    var neg = false
    var digits = v
    if v.starts_with("-"):
        neg = true
        digits = v[1:]
    if len(digits) < 1 or len(digits) > 9:
        return None
    var n = 0
    for c in digits:
        d = "0123456789".find(str(c))
        if d < 0:
            return None
        n = n * 10 + d
    if neg:
        return Some(-n)
    return Some(n)

def main():
    """Read the CSV from stdin and print per-key statistics."""
    text = read_file("/dev/stdin").unwrap_or("")
    lines = text.split("\n")
    var pairs: list[tuple[str, int]] = []
    var skipped = 0
    for i in range(1, len(lines)):
        line = lines[i]
        if len(line) == 0:
            continue
        parts = line.split(",")
        if len(parts) != 2 or not valid_key(parts[0]):
            eprint(f"malformed line: {line}")
            skipped += 1
            continue
        match parse_value(parts[1]):
            case Some(v):
                pairs.append((parts[0], v))
            case None:
                eprint(f"malformed line: {line}")
                skipped += 1
    pairs.sort()
    var i = 0
    while i < len(pairs):
        key = pairs[i][0]
        var j = i
        var total = 0
        while j < len(pairs) and pairs[j][0] == key:
            total += pairs[j][1]
            j += 1
        n = j - i
        mean = float(total) / float(n)
        var med = 0.0
        if n % 2 == 1:
            med = float(pairs[i + n / 2][1])
        else:
            med = float(pairs[i + n / 2 - 1][1] + pairs[i + n / 2][1]) / 2.0
        print(f"{key}\t{n}\t{mean:.2f}\t{med:.2f}")
        i = j
    print(f"skipped {skipped}")
```