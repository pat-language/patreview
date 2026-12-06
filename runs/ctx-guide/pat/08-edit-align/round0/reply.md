```pat
"""Edit distance with one optimal alignment chosen by a fixed traceback."""

def main() throws IoError:
    """Read two lines, print distance and alignment."""
    lines = open("/dev/stdin", "r")?.lines()?
    a = lines.get(0).unwrap_or("")
    b = lines.get(1).unwrap_or("")
    ac = list(a)
    bc = list(b)
    n = len(ac)
    m = len(bc)
    var d = [[0 for _ in range(m + 1)] for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            var c = 0
            if ac[i - 1] != bc[j - 1]:
                c = 1
            d[i][j] = min(min(d[i - 1][j - 1] + c, d[i - 1][j] + 1), d[i][j - 1] + 1)
    var top = ""
    var mid = ""
    var bot = ""
    var p = n
    var q = m
    while p > 0 or q > 0:
        var done = false
        if p > 0 and q > 0:
            var c = 0
            if ac[p - 1] != bc[q - 1]:
                c = 1
            if d[p][q] == d[p - 1][q - 1] + c:
                top = str(ac[p - 1]) + top
                bot = str(bc[q - 1]) + bot
                if c == 0:
                    mid = "|" + mid
                else:
                    mid = "*" + mid
                p -= 1
                q -= 1
                done = true
        if not done:
            if p > 0 and d[p][q] == d[p - 1][q] + 1:
                top = str(ac[p - 1]) + top
                bot = "-" + bot
                mid = " " + mid
                p -= 1
            else:
                top = "-" + top
                bot = str(bc[q - 1]) + bot
                mid = " " + mid
                q -= 1
    print(d[n][m])
    print(top)
    print(mid)
    print(bot)
```