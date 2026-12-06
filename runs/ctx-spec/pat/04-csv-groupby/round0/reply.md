```pat
"""CSV group-by with mean and median."""

def valid_key(k: str) -> bool:
    """Check a key's characters.

    k: the key.
    returns: true when non-empty and made of A-Z a-z 0-9 _.
    """
    if len(k) == 0:
        return false
    for c in k:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def valid_val(s: str) -> bool:
    """Check a value's spelling.

    s: the value text.
    returns: true when an optional minus then 1 to 9 digits.
    """
    var t = s
    if s.starts_with("-"):
        t = s[1:]
    if len(t) < 1 or len(t) > 9:
        return false
    for c in t:
        if c < '0' or c > '9':
            return false
    return true

def main():
    """Read the CSV from stdin and print group statistics."""
    var f = open("/dev/stdin", "r").unwrap()
    text = f.read().unwrap()
    lines = text.split("\n")
    var index: dict[str, int] = {}
    var keys: list[str] = []
    var groups: list[list[int]] = []
    var skipped = 0
    var first = true
    for line in lines:
        if first:
            first = false
            continue
        if line == "":
            continue
        parts = line.split(",")
        if len(parts) != 2 or not valid_key(parts[0]) or not valid_val(parts[1]):
            eprint("malformed line: " + line)
            skipped += 1
            continue
        k = parts[0]
        v = parts[1].parse_int().unwrap()
        match index.get(k):
            case Some(i):
                groups[i].append(v)
            case None:
                index.set(k, len(keys))
                keys.append(k)
                var g: list[int] = []
                g.append(v)
                groups.append(move g)
    for k in sorted(keys):
        i = index.get(k).unwrap()
        var xs = groups[i].clone()
        xs.sort()
        n = len(xs)
        var total = 0
        for x in xs:
            total += x
        mean = float(total) / float(n)
        var med = 0.0
        if n % 2 == 1:
            med = float(xs[n / 2])
        else:
            med = float(xs[n / 2 - 1] + xs[n / 2]) / 2.0
        print(f"{k}\t{n}\t{mean:.2f}\t{med:.2f}")
    print(f"skipped {skipped}")
```