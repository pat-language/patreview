```pat
"""Edit distance with one optimal alignment."""

def main():
    """Read two strings, print their distance and an alignment."""
    a = read_line().unwrap_or("")
    b = read_line().unwrap_or("")
    n = len(a)
    m = len(b)
    w = m + 1
    var d: list[int] = []
    for i in range(n + 1):
        for j in range(m + 1):
            if i == 0:
                d.append(j)
            elif j == 0:
                d.append(i)
            else:
                cost = 0 if a[i - 1] == b[j - 1] else 1
                best = min(d[(i - 1) * w + j - 1] + cost, d[(i - 1) * w + j] + 1, d[i * w + j - 1] + 1)
                d.append(best)
    var i = n
    var j = m
    var top = ""
    var mid = ""
    var bot = ""
    while i > 0 or j > 0:
        if i > 0 and j > 0:
            same = a[i - 1] == b[j - 1]
            cost = 0 if same else 1
            if d[i * w + j] == d[(i - 1) * w + j - 1] + cost:
                top += str(a[i - 1])
                bot += str(b[j - 1])
                mid += "|" if same else "*"
                i -= 1
                j -= 1
                continue
        if i > 0 and d[i * w + j] == d[(i - 1) * w + j] + 1:
            top += str(a[i - 1])
            bot += "-"
            mid += " "
            i -= 1
        else:
            top += "-"
            bot += str(b[j - 1])
            mid += " "
            j -= 1
    print(d[n * w + m])
    print(top.reversed())
    print(mid.reversed())
    print(bot.reversed())
```