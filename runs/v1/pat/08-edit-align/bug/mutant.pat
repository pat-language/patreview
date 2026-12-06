"""Edit distance with one optimal alignment."""

def main():
    """Read two strings, print the distance and an alignment."""
    a = read_line().unwrap().trim()
    b = read_line().unwrap().trim()
    n = len(a)
    m = len(b)
    w = m + 1
    var d: list[int] = []
    for k in range((n + 1) * w):
        d.append(0)
    for i in range(n + 1):
        for j in range(m + 1):
            if i == 0:
                d[j] = j
            elif j == 0:
                d[i * w] = i
            else:
                var c = 0 if a.byte(i - 1) == b.byte(j - 1) else 1
                d[i * w + j] = min(d[(i - 1) * w + j - 1] + c, d[(i - 1) * w + j] + 1, d[i * w + j - 1] + 1)
    var top: list[str] = []
    var mid: list[str] = []
    var bot: list[str] = []
    var i = n
    var j = m
    while i > 0 or j > 0:
        var moved = false
        if i > 0 and j > 0:
            var c = 0 if a.byte(i - 1) == b.byte(j - 1) else 1
            if d[i * w + j] == d[(i - 1) * w + j - 1] + c and (c == 0 or d[i * w + j] != d[(i - 1) * w + j] + 1):
                top.append(a.slice(i - 1, i))
                bot.append(b.slice(j - 1, j))
                mid.append("|" if c == 0 else "*")
                i -= 1
                j -= 1
                moved = true
        if not moved:
            if i > 0 and d[i * w + j] == d[(i - 1) * w + j] + 1:
                top.append(a.slice(i - 1, i))
                bot.append("-")
                mid.append(" ")
                i -= 1
            else:
                top.append("-")
                bot.append(b.slice(j - 1, j))
                mid.append(" ")
                j -= 1
    var s1 = ""
    var s2 = ""
    var s3 = ""
    var k = len(top) - 1
    while k >= 0:
        s1 = s1 + top[k]
        s2 = s2 + mid[k]
        s3 = s3 + bot[k]
        k -= 1
    print(d[n * w + m])
    print(s1)
    print(s2)
    print(s3)
