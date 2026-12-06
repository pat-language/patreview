```python
import sys

def main():
    data = sys.stdin.read().split("\n")
    a = data[0] if len(data) > 0 else ""
    b = data[1] if len(data) > 1 else ""
    a = a.strip("\r")
    b = b.strip("\r")
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        D[i][0] = i
    for j in range(m + 1):
        D[0][j] = j
    for i in range(1, n + 1):
        Di = D[i]
        Dp = D[i - 1]
        ai = a[i - 1]
        for j in range(1, m + 1):
            v = Dp[j - 1] + (ai != b[j - 1])
            u = Dp[j] + 1
            if u < v:
                v = u
            u = Di[j - 1] + 1
            if u < v:
                v = u
            Di[j] = v
    top = []
    mid = []
    bot = []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            x, y = a[i - 1], b[j - 1]
            top.append(x)
            bot.append(y)
            mid.append("|" if x == y else "*")
            i -= 1
            j -= 1
        elif i > 0 and D[i][j] == D[i - 1][j] + 1:
            top.append(a[i - 1])
            bot.append("-")
            mid.append(" ")
            i -= 1
        else:
            top.append("-")
            bot.append(b[j - 1])
            mid.append(" ")
            j -= 1
    out = [str(D[n][m]), "".join(reversed(top)), "".join(reversed(mid)), "".join(reversed(bot))]
    sys.stdout.write("\n".join(out) + "\n")

main()
```