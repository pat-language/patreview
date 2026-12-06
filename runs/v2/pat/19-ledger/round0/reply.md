```pat
"""Bank ledger: apply banking commands and print final balances."""

def is_name(s: str) -> bool:
    """Tell whether a token is a valid account name.

    s: the token.
    returns: true when it is one or more of A-Z a-z 0-9 _.
    """
    if len(s) == 0:
        return false
    for c in s:
        var ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z')
        ok = ok or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def all_digits(s: str) -> bool:
    """Tell whether a token is made only of decimal digits.

    s: the token.
    returns: true when it is non-empty and all digits.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def parse_amount(s: str) -> int:
    """Parse an amount into cents.

    s: the token.
    returns: the cents, or -1 when invalid or not positive.
    """
    parts = s.split(".")
    if len(parts) != 2:
        return -1
    if not all_digits(parts[0]) or not all_digits(parts[1]) or len(parts[1]) != 2:
        return -1
    whole = parts[0].parse_int().unwrap_or(-1)
    if whole < 0:
        return -1
    cents = whole * 100 + parts[1].parse_int().unwrap_or(0)
    if cents <= 0:
        return -1
    return cents

def fmt(c: int) -> str:
    """Format cents as units with two decimals.

    c: the cents.
    returns: the text.
    """
    frac = c % 100
    var p = f"{frac}"
    if frac < 10:
        p = "0" + p
    return f"{c / 100}.{p}"

def reject(n: int, msg: str):
    """Print a rejection line.

    n: the line number.
    msg: the message.
    """
    print(f"line {n}: {msg}")

def run(accts: var dict[str, int], toks: list[str], n: int):
    """Apply one command.

    accts: the accounts, balances in cents.
    toks: the tokens of the line.
    n: the line number.
    """
    cmd = toks[0]
    k = len(toks)
    var want = 0
    var has_amt = false
    var two = false
    match cmd:
        case "open":
            want = 2
        case "balance":
            want = 2
        case "deposit":
            want = 3
            has_amt = true
        case "withdraw":
            want = 3
            has_amt = true
        case "transfer":
            want = 4
            has_amt = true
            two = true
        case _:
            want = 0
    if want == 0 or k != want:
        reject(n, "bad command")
        return
    if not is_name(toks[1]):
        reject(n, "bad command")
        return
    if two and not is_name(toks[2]):
        reject(n, "bad command")
        return
    var amt = 0
    if has_amt:
        amt = parse_amount(toks[k - 1])
        if amt < 0:
            reject(n, "bad command")
            return
    a = toks[1]
    if cmd == "open":
        if accts.contains(a):
            reject(n, f"account exists {a}")
        else:
            accts.set(a, 0)
        return
    if not accts.contains(a):
        reject(n, f"unknown account {a}")
        return
    if two:
        b = toks[2]
        if not accts.contains(b):
            reject(n, f"unknown account {b}")
            return
        if a == b:
            reject(n, "same account")
            return
        if accts[a] < amt:
            reject(n, "insufficient funds")
            return
        accts.set(a, accts[a] - amt)
        accts.set(b, accts[b] + amt)
        return
    if cmd == "balance":
        print(f"{a} {fmt(accts[a])}")
    elif cmd == "deposit":
        accts.set(a, accts[a] + amt)
    else:
        if accts[a] < amt:
            reject(n, "insufficient funds")
        else:
            accts.set(a, accts[a] - amt)

def main():
    """Read commands from stdin and print the ledger report."""
    text = read_file("/dev/stdin").unwrap_or("")
    var accts: dict[str, int] = {}
    lines = text.split("\n")
    for i, line in enumerate(lines):
        toks = [t for t in line.split(" ") if len(t) > 0]
        if len(toks) == 0:
            continue
        run(accts, toks, i + 1)
    print("---")
    for name in sorted(accts.keys()):
        print(f"{name} {fmt(accts[name])}")
```