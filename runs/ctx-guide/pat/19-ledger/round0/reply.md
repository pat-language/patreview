```pat
"""Bank ledger: apply commands to accounts and print the final balances."""

def is_name(s: str) -> bool:
    """Check that a string is a valid account name.

    s: the text.
    returns: true when it is one or more of A-Z a-z 0-9 _.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def parse_amount(s: str) -> int:
    """Parse an amount such as 12.50 into cents.

    s: the text.
    returns: the cents, or -1 when the text is malformed.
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
    """Format cents as units with two decimals.

    c: the cents.
    returns: the text.
    """
    whole = c / 100
    frac = c % 100
    return f"{whole}.{frac:02d}"

def handle(toks: list[str], n: int, accts: var dict[str, int]) -> str:
    """Apply one command.

    toks: the tokens of the line.
    n: the line number.
    accts: the balances in cents.
    returns: the output line, or an empty string for none.
    """
    cmd = toks[0]
    k = len(toks)
    var valid = false
    var amt = 0
    if cmd == "open" or cmd == "balance":
        valid = k == 2 and is_name(toks[1])
    elif cmd == "deposit" or cmd == "withdraw":
        if k == 3 and is_name(toks[1]):
            amt = parse_amount(toks[2])
            valid = amt > 0
    elif cmd == "transfer":
        if k == 4 and is_name(toks[1]) and is_name(toks[2]):
            amt = parse_amount(toks[3])
            valid = amt > 0
    if not valid:
        return f"line {n}: bad command"
    if cmd == "open":
        if toks[1] in accts:
            return f"line {n}: account exists {toks[1]}"
        accts.set(toks[1], 0)
        return ""
    var named: list[str] = [toks[1]]
    if cmd == "transfer":
        named.append(toks[2])
    for a in named:
        if not (a in accts):
            return f"line {n}: unknown account {a}"
    if cmd == "balance":
        return f"{toks[1]} {fmt(accts[toks[1]])}"
    if cmd == "deposit":
        accts.set(toks[1], accts[toks[1]] + amt)
        return ""
    if cmd == "withdraw":
        if accts[toks[1]] < amt:
            return f"line {n}: insufficient funds"
        accts.set(toks[1], accts[toks[1]] - amt)
        return ""
    if toks[1] == toks[2]:
        return f"line {n}: same account"
    if accts[toks[1]] < amt:
        return f"line {n}: insufficient funds"
    accts.set(toks[1], accts[toks[1]] - amt)
    accts.set(toks[2], accts[toks[2]] + amt)
    return ""

def main() throws IoError:
    """Read commands from stdin and print results and final balances.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var accts: dict[str, int] = {}
    for i, line in enumerate(lines, 1):
        toks = [w for w in line.split(" ") if w != ""]
        if len(toks) == 0:
            continue
        out = handle(toks, i, accts)
        if out != "":
            print(out)
    print("---")
    names = sorted(accts.keys())
    for nm in names:
        print(f"{nm} {fmt(accts[nm])}")
```