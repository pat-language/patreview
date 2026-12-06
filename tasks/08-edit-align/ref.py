import sys


def main():
    lines = sys.stdin.read().split("\n")
    a, b = lines[0], lines[1]
    n, m = len(a), len(b)
    D = [list(range(m + 1))]
    for i in range(1, n + 1):
        prev = D[i - 1]
        row = [i] + [0] * m
        ai = a[i - 1]
        for j in range(1, m + 1):
            d = prev[j - 1] + (ai != b[j - 1])
            u = prev[j] + 1
            l = row[j - 1] + 1
            row[j] = d if d <= u and d <= l else (u if u <= l else l)
        D.append(row)
    top, mid, bot = [], [], []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            top.append(a[i - 1]); bot.append(b[j - 1])
            mid.append("|" if a[i - 1] == b[j - 1] else "*")
            i -= 1; j -= 1
        elif i > 0 and D[i][j] == D[i - 1][j] + 1:
            top.append(a[i - 1]); bot.append("-"); mid.append(" ")
            i -= 1
        else:
            top.append("-"); bot.append(b[j - 1]); mid.append(" ")
            j -= 1
    r = lambda x: "".join(reversed(x))
    sys.stdout.write(f"{D[n][m]}\n{r(top)}\n{r(mid)}\n{r(bot)}\n")


main()
