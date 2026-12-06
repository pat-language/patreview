```pat
"""Newick tree statistics: parse each line and print counts, depth and total length."""

def is_digit(c: char) -> bool:
    """Test for a decimal digit.

    c: the character.
    returns: true when c is 0-9.
    """
    return c >= '0' and c <= '9'

def is_name(c: char) -> bool:
    """Test for a name character.

    c: the character.
    returns: true when c is in [A-Za-z0-9_].
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or is_digit(c) or c == '_'

def scan_tail(s: list[char], start: int) -> (int, int):
    """Scan a name and an optional length.

    s: the line.
    start: where the name begins.
    returns: new position and length in thousandths; position -1 on error.
    """
    n = len(s)
    var p = start
    while p < n and is_name(s[p]):
        p += 1
    var milli = 0
    if p < n and s[p] == ':':
        p += 1
        var cnt = 0
        var ip = 0
        while p < n and is_digit(s[p]):
            ip = ip * 10 + (int(s[p]) - 48)
            cnt += 1
            p += 1
        if cnt == 0:
            return (-1, 0)
        milli = ip * 1000
        if p < n and s[p] == '.':
            p += 1
            var fc = 0
            var scale = 100
            var frac = 0
            while p < n and is_digit(s[p]):
                if fc < 3:
                    frac += (int(s[p]) - 48) * scale
                    scale = scale / 10
                fc += 1
                p += 1
            if fc == 0:
                return (-1, 0)
            milli += frac
    return (p, milli)

def process(line: str) -> str:
    """Compute the statistics line for one tree.

    line: the input line.
    returns: the output text.
    """
    s = list(line)
    n = len(s)
    var i = 0
    var open = 0
    var leaves = 0
    var internal = 0
    var depth = 0
    var total = 0
    var mode = 0
    var ok = true
    var done = false
    while ok and not done:
        if i >= n:
            ok = false
        elif mode == 0:
            if s[i] == '(':
                open += 1
                internal += 1
                i += 1
            else:
                r = scan_tail(s, i)
                if r[0] < 0:
                    ok = false
                else:
                    i = r[0]
                    total += r[1]
                    leaves += 1
                    if open > depth:
                        depth = open
                    mode = 1
        else:
            c = s[i]
            if c == ',':
                if open == 0:
                    ok = false
                else:
                    i += 1
                    mode = 0
            elif c == ')':
                if open == 0:
                    ok = false
                else:
                    open -= 1
                    r = scan_tail(s, i + 1)
                    if r[0] < 0:
                        ok = false
                    else:
                        i = r[0]
                        total += r[1]
            elif c == ';':
                if open == 0 and i == n - 1:
                    done = true
                else:
                    ok = false
            else:
                ok = false
    if not ok:
        return "error"
    frac = total % 1000
    whole = total / 1000
    return f"leaves={leaves} internal={internal} depth={depth} length={whole}.{frac:03d}0"

def main() throws IoError:
    """Read trees from stdin and print their statistics.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    for line in lines:
        if line == "":
            continue
        print(process(line))
```