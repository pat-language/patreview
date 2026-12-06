```pat
"""Bank ledger."""

def valid_name(s: str) -> bool:
    """Check an account name.

    s: the candidate.
    returns: true when it is one or more of A-Z a-z 0-9 _.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def parse_amt(s: str) -> int:
    """Parse an amount into cents.

    s: the candidate.
    returns: the cents, or -1 when invalid or not positive.
    """
    var n = len(s)
    if n < 4:
        return -1
    if s[n - 3] != '.':
        return -1
    var v = 0
    var i = 0
    for c in s:
        if i != n - 3:
            var d = "0123456789".find(str(c))
            if d < 0:
                return -1
            v = v * 10 + d
        i += 1
    if v <= 0:
        return -1
    return v

def fmt(c: int) -> str:
    """Format cents as units.

    c: the cents.
    returns: text with two decimals.
    """
    return f"{c / 100}.{c % 100:02d}"

def process(acc: var dict[str, int], toks: list[str], n: int, out: var list[str]):
    """Apply one command.

    acc: the accounts.
    toks: the line's tokens.
    n: the line number.
    out: the output lines.
    """
    var k = len(toks)
    var cmd = toks[0]
    var amt = 0
    var names: list[str] = []
    if cmd == "open" or cmd == "balance":
        if k != 2 or not valid_name(toks[1]):
            out.append(f"line {n}: bad command")
            return
        names.append(toks[1])
    elif cmd == "deposit" or cmd == "withdraw":
        if k != 3 or not valid_name(toks[1]):
            out.append(f"line {n}: bad command")
            return
        amt = parse_amt(toks[2])
        if amt < 0:
            out.append(f"line {n}: bad command")
            return
        names.append(toks[1])
    elif cmd == "transfer":
        if k != 4 or not valid_name(toks[1]) or not valid_name(toks[2]):
            out.append(f"line {n}: bad command")
            return
        amt = parse_amt(toks[3])
        if amt < 0:
            out.append(f"line {n}: bad command")
            return
        names.append(toks[1])
        names.append(toks[2])
    else:
        out.append(f"line {n}: bad command")
        return
    if cmd == "open":
        if acc.contains(names[0]):
            out.append(f"line {n}: account exists {names[0]}")
            return
        acc.set(names[0], 0)
        return
    for nm in names:
        if not acc.contains(nm):
            out.append(f"line {n}: unknown account {nm}")
            return
    if cmd == "balance":
        out.append(f"{names[0]} {fmt(acc.get(names[0]).unwrap())}")
        return
    if cmd == "deposit":
        acc.set(names[0], acc.get(names[0]).unwrap() + amt)
        return
    if cmd == "withdraw":
        var b = acc.get(names[0]).unwrap()
        if b < amt:
            out.append(f"line {n}: insufficient funds")
            return
        acc.set(names[0], b - amt)
        return
    if names[0] == names[1]:
        out.append(f"line {n}: same account")
        return
    var fb = acc.get(names[0]).unwrap()
    if fb < amt:
        out.append(f"line {n}: insufficient funds")
        return
    acc.set(names[0], fb - amt)
    acc.set(names[1], acc.get(names[1]).unwrap() + amt)

def main():
    """Read commands from stdin and print the ledger report."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var acc: dict[str, int] = {}
    var out: list[str] = []
    var n = 0
    for line in text.split("\n"):
        n += 1
        var toks: list[str] = []
        for p in line.split(" "):
            if len(p) > 0:
                toks.append(p)
        if len(toks) == 0:
            continue
        process(acc, toks, n, out)
    for o in out:
        print(o)
    print("---")
    for k in sorted(acc.keys()):
        print(f"{k} {fmt(acc.get(k).unwrap())}")
```