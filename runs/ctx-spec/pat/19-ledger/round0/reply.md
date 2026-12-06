```pat
"""Bank ledger: apply commands to accounts and print the balances."""

def is_name(s: str) -> bool:
    """Tell whether s is a valid account name.

    s: the candidate.
    returns: true when s is one or more of A-Z a-z 0-9 _.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def all_digits(s: str) -> bool:
    """Tell whether s is made only of decimal digits.

    s: the text.
    returns: true when s is non-empty and all digits.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def parse_amt(s: str) -> int:
    """Parse an amount into cents.

    s: the token.
    returns: the cents, or -1 when invalid or zero.
    """
    parts = s.split(".")
    if len(parts) != 2:
        return -1
    if not all_digits(parts[0]) or len(parts[1]) != 2 or not all_digits(parts[1]):
        return -1
    match parts[0].parse_int():
        case Some(w):
            if w > 90000000000000000:
                return -1
            v = w * 100 + parts[1].parse_int().unwrap_or(0)
            if v <= 0:
                return -1
            return v
        case None:
            return -1

def fmt(c: int) -> str:
    """Format cents as units with two decimals.

    c: the cents.
    returns: the text.
    """
    whole = c / 100
    frac = c % 100
    return f"{whole}.{frac:02d}"

def step(bal: var dict[str, int], toks: list[str]) -> str:
    """Apply one command.

    bal: the balances in cents.
    toks: the tokens of the line, non-empty.
    returns: "" on silent success, "E:msg" on rejection, "O:text" for output.
    """
    bad = "E:bad command"
    cmd = toks[0]
    k = len(toks)
    if cmd == "open":
        if k != 2 or not is_name(toks[1]):
            return bad
        a = toks[1]
        if bal.contains(a):
            return "E:account exists " + a
        bal.set(a, 0)
        return ""
    if cmd == "balance":
        if k != 2 or not is_name(toks[1]):
            return bad
        a = toks[1]
        if not bal.contains(a):
            return "E:unknown account " + a
        return "O:" + a + " " + fmt(bal[a])
    if cmd == "deposit" or cmd == "withdraw":
        if k != 3 or not is_name(toks[1]):
            return bad
        amt = parse_amt(toks[2])
        if amt < 0:
            return bad
        a = toks[1]
        if not bal.contains(a):
            return "E:unknown account " + a
        cur = bal[a]
        if cmd == "deposit":
            bal.set(a, cur + amt)
        else:
            if cur < amt:
                return "E:insufficient funds"
            bal.set(a, cur - amt)
        return ""
    if cmd == "transfer":
        if k != 4 or not is_name(toks[1]) or not is_name(toks[2]):
            return bad
        amt = parse_amt(toks[3])
        if amt < 0:
            return bad
        f = toks[1]
        t = toks[2]
        if not bal.contains(f):
            return "E:unknown account " + f
        if not bal.contains(t):
            return "E:unknown account " + t
        if f == t:
            return "E:same account"
        fb = bal[f]
        if fb < amt:
            return "E:insufficient funds"
        tb = bal[t]
        bal.set(f, fb - amt)
        bal.set(t, tb + amt)
        return ""
    return bad

def main():
    """Read commands from stdin and print results and final balances."""
    text = read_file("/dev/stdin").unwrap_or("")
    var bal: dict[str, int] = {}
    var n = 0
    for line in text.split("\n"):
        n += 1
        var toks: list[str] = []
        for t in line.split(" "):
            if len(t) > 0:
                toks.append(t)
        if len(toks) == 0:
            continue
        r = step(bal, toks)
        if len(r) > 0:
            if r.starts_with("E:"):
                print(f"line {n}: {r.slice(2, len(r))}")
            else:
                print(r.slice(2, len(r)))
    print("---")
    for name in sorted(bal.keys()):
        print(name + " " + fmt(bal[name]))
```