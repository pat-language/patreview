```pat
"""Levenshtein distance of two strings with one optimal alignment from a fixed traceback rule."""

def main() throws IoError:
    """Read two lines, print the distance and the alignment.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    parts = text.split("\n")
    a = parts[0] if len(parts) > 0 else ""
    b = parts[1] if len(parts) > 1 else ""
    n = len(a)
    m = len(b)
    w = m + 1
    var d = [0 for _ in range((n + 1) * w)]
    for i in range(n + 1):
        d[i * w] = i
    for j in range(m + 1):
        d[j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            diag = d[(i - 1) * w + j - 1] + cost
            up = d[(i - 1) * w + j] + 1
            left = d[i * w + j - 1] + 1
            d[i * w + j] = min(min(diag, up), left)
    var top = ""
    var mid = ""
    var bot = ""
    var i = n
    var j = m
    while i > 0 or j > 0:
        var done = false
        if i > 0 and j > 0:
            same = a[i - 1] == b[j - 1]
            cost = 0 if same else 1
            if d[i * w + j] == d[(i - 1) * w + j - 1] + cost:
                top = str(a[i - 1]) + top
                bot = str(b[j - 1]) + bot
                mid = ("|" if same else "*") + mid
                i -= 1
                j -= 1
                done = true
        if not done:
            if i > 0 and d[i * w + j] == d[(i - 1) * w + j] + 1:
                top = str(a[i - 1]) + top
                bot = "-" + bot
                mid = " " + mid
                i -= 1
            else:
                top = "-" + top
                bot = str(b[j - 1]) + bot
                mid = " " + mid
                j -= 1
    print(d[n * w + m])
    print(top)
    print(mid)
    print(bot)
```