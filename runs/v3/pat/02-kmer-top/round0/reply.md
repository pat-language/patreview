```pat
"""Top canonical k-mers."""

def main():
    """Count canonical k-mers from stdin and print the top N."""
    text = read_file("/dev/stdin").unwrap()
    lines = text.split("\n")
    parts = lines[0].split(" ")
    k = parts[0].parse_int().unwrap()
    n = parts[1].parse_int().unwrap()
    mask = (1 << (2 * k)) - 1
    top = 2 * (k - 1)
    var d: dict[int, int] = {}
    for li in range(1, len(lines)):
        line = lines[li]
        var fwd = 0
        var rc = 0
        var valid = 0
        for ch in line:
            code = match ch:
                case 'A': 0
                case 'C': 1
                case 'G': 2
                case 'T': 3
                case _: -1
            if code < 0:
                valid = 0
                fwd = 0
                rc = 0
            else:
                fwd = ((fwd << 2) | code) & mask
                rc = (rc >> 2) | ((3 - code) << top)
                valid += 1
                if valid >= k:
                    key = fwd if fwd < rc else rc
                    d.set(key, d.get(key).unwrap_or(0) + 1)
    var rows: list[tuple[int, int]] = []
    for key, cnt in d.items():
        rows.append((-cnt, key))
    rows.sort()
    letters = "ACGT"
    var m = len(rows)
    if n < m:
        m = n
    for i in range(m):
        row = rows[i]
        key = row[1]
        var s = ""
        for j in range(k):
            dg = (key >> (2 * (k - 1 - j))) & 3
            s = s + letters.slice(dg, dg + 1)
        print(f"{s}\t{-row[0]}")
```