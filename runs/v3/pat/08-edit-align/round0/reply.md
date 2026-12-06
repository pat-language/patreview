```pat
"""Edit distance with one optimal alignment."""

def cost(x: char, y: char) -> int:
    """Substitution cost of two characters.

    x: the first character.
    y: the second character.
    returns: 0 if equal, else 1.
    """
    if x == y:
        return 0
    return 1

def main():
    """Read two strings, print the distance and the traceback alignment."""
    a = read_line().unwrap_or("").trim()
    b = read_line().unwrap_or("").trim()
    n = len(a)
    m = len(b)
    w = m + 1
    var d: list[int] = []
    for k in range((n + 1) * w):
        d.append(0)
    for i in range(n + 1):
        d[i * w] = i
    for j in range(m + 1):
        d[j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i * w + j] = min(d[(i - 1) * w + j - 1] + cost(a[i - 1], b[j - 1]), d[(i - 1) * w + j] + 1, d[i * w + j - 1] + 1)
    var top = ""
    var mid = ""
    var bot = ""
    var i = n
    var j = m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and d[i * w + j] == d[(i - 1) * w + j - 1] + cost(a[i - 1], b[j - 1]):
            top = str(a[i - 1]) + top
            bot = str(b[j - 1]) + bot
            if a[i - 1] == b[j - 1]:
                mid = "|" + mid
            else:
                mid = "*" + mid
            i -= 1
            j -= 1
        elif i > 0 and d[i * w + j] == d[(i - 1) * w + j] + 1:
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