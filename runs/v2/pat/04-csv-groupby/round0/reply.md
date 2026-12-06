```pat
"""CSV group-by with per-key count, mean and median."""

ALNUM = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_"
DIGITS = "0123456789"

def valid_key(key: str) -> bool:
    """Tell whether a key is non-empty and made of letters, digits and underscores.

    key: the candidate key.
    returns: true when valid.
    """
    if len(key) == 0:
        return false
    for c in key:
        if ALNUM.find(str(c)) < 0:
            return false
    return true

def parse_value(s: str) -> Option[int]:
    """Parse an optional minus followed by 1 to 9 digits.

    s: the candidate value.
    returns: the number, or None when malformed.
    """
    var neg = false
    var start = 0
    if len(s) > 0 and s[0] == '-':
        neg = true
        start = 1
    var nd = len(s) - start
    if nd < 1 or nd > 9:
        return None
    var total = 0
    for c in s[start:len(s)]:
        var d = DIGITS.find(str(c))
        if d < 0:
            return None
        total = total * 10 + d
    if neg:
        return Some(-total)
    return Some(total)

def fmt_cents(c: int) -> str:
    """Format hundredths as a decimal with two digits.

    c: the value times 100.
    returns: the text, such as `-0.50`.
    """
    var sign = ""
    var a = c
    if c < 0:
        sign = "-"
        a = -c
    var whole = a / 100
    var frac = a % 100
    if frac < 10:
        return f"{sign}{whole}.0{frac}"
    return f"{sign}{whole}.{frac}"

def emit(key: str, vals: list[int]):
    """Print the statistics line of one group.

    key: the group key.
    vals: its values, sorted ascending.
    """
    var n = len(vals)
    var total = 0
    for v in vals:
        total += v
    var m = total * 100
    var am = m
    if m < 0:
        am = -m
    var q = (2 * am + n) / (2 * n)
    var mean_c = q
    if m < 0:
        mean_c = -q
    var med_c = 0
    if n % 2 == 1:
        med_c = vals[n / 2] * 100
    else:
        med_c = (vals[n / 2 - 1] + vals[n / 2]) * 50
    print(f"{key}\t{n}\t{fmt_cents(mean_c)}\t{fmt_cents(med_c)}")

def main():
    """Read the CSV from stdin and print per-key statistics."""
    var f = open("/dev/stdin", "r").unwrap()
    var text = f.read().unwrap()
    var pairs: list[tuple[str, int]] = []
    var skipped = 0
    var first = true
    for line in text.split("\n"):
        if first:
            first = false
            continue
        if len(line) == 0:
            continue
        var parts = line.split(",")
        if len(parts) != 2:
            eprint(f"malformed: {line}")
            skipped += 1
            continue
        var key = parts[0]
        if not valid_key(key):
            eprint(f"malformed: {line}")
            skipped += 1
            continue
        match parse_value(parts[1]):
            case Some(v):
                pairs.append((key, v))
            case None:
                eprint(f"malformed: {line}")
                skipped += 1
    pairs.sort()
    var cur = ""
    var have = false
    var vals: list[int] = []
    for k, v in pairs:
        if have and k != cur:
            emit(cur, vals)
            vals = []
        cur = k
        have = true
        vals.append(v)
    if have:
        emit(cur, vals)
    print(f"skipped {skipped}")
```