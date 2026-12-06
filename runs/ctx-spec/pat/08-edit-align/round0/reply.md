```pat
"""Edit distance with one optimal alignment."""

def main():
    """Read two strings, print the distance and a traceback alignment."""
    var a = read_line().unwrap_or("")
    var b = read_line().unwrap_or("")
    var n = len(a)
    var m = len(b)
    var w = m + 1
    var d: list[int] = []
    for i in range(n + 1):
        for j in range(m + 1):
            if i == 0:
                d.append(j)
            elif j == 0:
                d.append(i)
            else:
                var c = 0
                if a[i - 1] != b[j - 1]:
                    c = 1
                var best = d[(i - 1) * w + j - 1] + c
                var up = d[(i - 1) * w + j] + 1
                var left = d[i * w + j - 1] + 1
                if up < best:
                    best = up
                if left < best:
                    best = left
                d.append(best)
    var top: list[str] = []
    var mid: list[str] = []
    var bot: list[str] = []
    var i = n
    var j = m
    while i > 0 or j > 0:
        var moved = false
        if i > 0 and j > 0:
            var c = 0
            if a[i - 1] != b[j - 1]:
                c = 1
            if d[i * w + j] == d[(i - 1) * w + j - 1] + c:
                top.append(str(a[i - 1]))
                bot.append(str(b[j - 1]))
                if c == 0:
                    mid.append("|")
                else:
                    mid.append("*")
                i -= 1
                j -= 1
                moved = true
        if not moved:
            if i > 0 and d[i * w + j] == d[(i - 1) * w + j] + 1:
                top.append(str(a[i - 1]))
                mid.append(" ")
                bot.append("-")
                i -= 1
            else:
                top.append("-")
                mid.append(" ")
                bot.append(str(b[j - 1]))
                j -= 1
    var rt: list[str] = []
    var rm: list[str] = []
    var rb: list[str] = []
    var k = len(top) - 1
    while k >= 0:
        rt.append(top[k])
        rm.append(mid[k])
        rb.append(bot[k])
        k -= 1
    print(d[n * w + m])
    print("".join(rt))
    print("".join(rm))
    print("".join(rb))
```