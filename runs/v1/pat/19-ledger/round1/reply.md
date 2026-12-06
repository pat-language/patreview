The cause is `d.set(k, d.get(k).unwrap() + amt)`: `set` takes `d` as a mutable borrow while the argument reads `d`. I now read each value into a local before calling `set`. I did not compile this version.

```pat
"""Bank ledger."""

def is_digit(c: char) -> bool:
    """Whether c is a decimal digit.

    c: the character.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def valid_acc(s: str) -> bool:
    """Whether s is a valid account name.

    s: the text.
    returns: true when non-empty and made of letters, digits, underscore.
    """
    if len(s) == 0:
        return false
    for c in s:
        var ok = is_digit(c) or (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'
        if not ok:
            return false
    return true

def parse_amt(s: str) -> int:
    """Parse an amount into cents.

    s: the text.
    returns: the cents, or -1 when invalid.
    """
    var n = len(s)
    if n < 4:
        return -1
    if s[n - 3] != '.':
        return -1
    var ip = s[0:n - 3]
    var fp = s[n - 2:n]
    for c in ip:
        if not is_digit(c):
            return -1
    for c in fp:
        if not is_digit(c):
            return -1
    var iv = ip.parse_int().unwrap_or(-1)
    if iv < 0:
        return -1
    var r = iv * 100 + fp.parse_int().unwrap_or(0)
    if r <= 0:
        return -1
    return r

def fmt(c: int) -> str:
    """Format cents as units.

    c: the cents.
    returns: the text with two decimals.
    """
    var f = c % 100
    var fs = str(f)
    if f < 10:
        fs = "0" + fs
    return str(c / 100) + "." + fs

def apply(d: var dict[str, int], toks: list[str], n: int):
    """Apply one command.

    d: the accounts.
    toks: the tokens of the line.
    n: the line number.
    """
    var cmd = toks[0]
    var k = len(toks)
    var bad = true
    var amt = 0
    var nacc = 0
    if cmd == "open" and k == 2:
        nacc = 1
        bad = not valid_acc(toks[1])
    elif cmd == "balance" and k == 2:
        nacc = 1
        bad = not valid_acc(toks[1])
    elif (cmd == "deposit" or cmd == "withdraw") and k == 3:
        nacc = 1
        amt = parse_amt(toks[2])
        bad = not (valid_acc(toks[1]) and amt > 0)
    elif cmd == "transfer" and k == 4:
        nacc = 2
        amt = parse_amt(toks[3])
        bad = not (valid_acc(toks[1]) and valid_acc(toks[2]) and amt > 0)
    if bad:
        print(f"line {n}: bad command")
        return
    if cmd == "open":
        if d.contains(toks[1]):
            print(f"line {n}: account exists {toks[1]}")
            return
        d.set(toks[1], 0)
        return
    for i in range(nacc):
        if not d.contains(toks[1 + i]):
            print(f"line {n}: unknown account {toks[1 + i]}")
            return
    if cmd == "balance":
        var bb = d.get(toks[1]).unwrap()
        print(f"{toks[1]} {fmt(bb)}")
    elif cmd == "deposit":
        var b = d.get(toks[1]).unwrap()
        var nb = b + amt
        d.set(toks[1], nb)
    elif cmd == "withdraw":
        var b = d.get(toks[1]).unwrap()
        if b < amt:
            print(f"line {n}: insufficient funds")
            return
        var nb = b - amt
        d.set(toks[1], nb)
    else:
        if toks[1] == toks[2]:
            print(f"line {n}: same account")
            return
        var b = d.get(toks[1]).unwrap()
        if b < amt:
            print(f"line {n}: insufficient funds")
            return
        var b2 = d.get(toks[2]).unwrap()
        var nb = b - amt
        var nb2 = b2 + amt
        d.set(toks[1], nb)
        d.set(toks[2], nb2)

def main():
    """Read commands from stdin and print the report."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    var d: dict[str, int] = {}
    var n = 0
    for line in lines:
        n += 1
        var toks: list[str] = []
        for t in line.split(" "):
            var u = t.trim()
            if len(u) > 0:
                toks.append(u)
        if len(toks) == 0:
            continue
        apply(d, toks, n)
    print("---")
    var names = d.keys()
    names.sort()
    for a in names:
        var v = d.get(a).unwrap()
        print(f"{a} {fmt(v)}")
```