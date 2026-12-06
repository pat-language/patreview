```pat
"""Apply banking commands from stdin, report rejections, print final balances."""

def valid_name(s: str) -> bool:
    """Check an account name.

    s: the token.
    returns: true when it is one or more of A-Z a-z 0-9 _.
    """
    if len(s) == 0:
        return false
    for c in s:
        good = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not good:
            return false
    return true

def parse_amount(s: str) -> int:
    """Parse an amount into cents.

    s: the token.
    returns: the cents, or -1 when the token is not a valid amount.
    """
    n = len(s)
    if n < 4:
        return -1
    if s[n - 3] != '.':
        return -1
    var v = 0
    for i in range(n):
        if i == n - 3:
            continue
        c = s[i]
        if c < '0' or c > '9':
            return -1
        v = v * 10 + (int(c) - 48)
        if v > 1000000000000000:
            return -1
    return v

def fmt(c: int) -> str:
    """Format cents as units.

    c: the cents.
    returns: text such as 7.50.
    """
    return f"{c / 100}.{c % 100:02d}"

def main() throws IoError:
    """Read the commands and run the ledger.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var bal: dict[str, int] = {}
    for i, line in enumerate(lines, 1):
        t = [w for w in line.split(" ") if w != ""]
        n = len(t)
        if n == 0:
            continue
        cmd = t[0]
        var ok = false
        var amt = 0
        if cmd == "open":
            ok = n == 2 and valid_name(t[1])
        elif cmd == "balance":
            ok = n == 2 and valid_name(t[1])
        elif cmd == "deposit" or cmd == "withdraw":
            ok = n == 3 and valid_name(t[1])
            if ok:
                amt = parse_amount(t[2])
                ok = amt > 0
        elif cmd == "transfer":
            ok = n == 4 and valid_name(t[1]) and valid_name(t[2])
            if ok:
                amt = parse_amount(t[3])
                ok = amt > 0
        if not ok:
            print(f"line {i}: bad command")
            continue
        if cmd == "open":
            if t[1] in bal:
                print(f"line {i}: account exists {t[1]}")
            else:
                bal.set(t[1], 0)
        elif cmd == "balance":
            if t[1] not in bal:
                print(f"line {i}: unknown account {t[1]}")
            else:
                print(f"{t[1]} {fmt(bal[t[1]])}")
        elif cmd == "deposit":
            if t[1] not in bal:
                print(f"line {i}: unknown account {t[1]}")
            else:
                bal[t[1]] += amt
        elif cmd == "withdraw":
            if t[1] not in bal:
                print(f"line {i}: unknown account {t[1]}")
            elif bal[t[1]] < amt:
                print(f"line {i}: insufficient funds")
            else:
                bal[t[1]] -= amt
        else:
            if t[1] not in bal:
                print(f"line {i}: unknown account {t[1]}")
            elif t[2] not in bal:
                print(f"line {i}: unknown account {t[2]}")
            elif t[1] == t[2]:
                print(f"line {i}: same account")
            elif bal[t[1]] < amt:
                print(f"line {i}: insufficient funds")
            else:
                bal[t[1]] -= amt
                bal[t[2]] += amt
    print("---")
    for k in sorted(bal.keys()):
        print(f"{k} {fmt(bal[k])}")
```