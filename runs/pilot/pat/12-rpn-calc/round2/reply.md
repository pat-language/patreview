I couldn't find where the overflow panic comes from. The values are said to fit in 64 bits, so my best guess is the literal parse (`parse_int` on a value near the limit) or `min / -1`, which I haven't confirmed. I now parse integers by hand with wrapping arithmetic. `+`, `-` and `*` also wrap, and a divisor of `-1` is handled specially, so none of these can panic on overflow. I haven't compiled or run this version.

```pat
"""RPN calculator with per-line errors."""

def is_int(tok: str) -> bool:
    """Tell whether a token is an integer literal.

    tok: the token.
    returns: true for an optional minus followed by digits.
    """
    var start = 0
    if tok.starts_with("-"):
        start = 1
    if len(tok) <= start:
        return false
    var i = 0
    for c in tok:
        if i >= start:
            if c < '0' or c > '9':
                return false
        i += 1
    return true

def parse_lit(tok: str) -> int:
    """Parse an integer literal with wrapping arithmetic.

    tok: a valid integer token.
    returns: its value.
    """
    var neg = false
    var v = 0
    var i = 0
    for c in tok:
        if i == 0 and c == '-':
            neg = true
        else:
            d = "0123456789".find(str(c))
            if neg:
                v = v.wrapping_mul(10).wrapping_sub(d)
            else:
                v = v.wrapping_mul(10).wrapping_add(d)
        i += 1
    return v

def eval_line(line: str) -> str:
    """Evaluate one RPN expression.

    line: the expression.
    returns: the result text or an error message.
    """
    var st: list[int] = []
    for tok in line.split(" "):
        if tok == "":
            continue
        if is_int(tok):
            st.append(parse_lit(tok))
        elif tok == "dup":
            n = len(st)
            if n < 1:
                return "error: stack underflow"
            top = st[n - 1]
            st.append(top)
        elif tok == "drop":
            if len(st) < 1:
                return "error: stack underflow"
            st.pop()
        elif tok == "swap":
            n = len(st)
            if n < 2:
                return "error: stack underflow"
            st.swap(n - 1, n - 2)
        elif tok == "+" or tok == "-" or tok == "*" or tok == "/" or tok == "%":
            if len(st) < 2:
                return "error: stack underflow"
            b = st.pop().unwrap()
            a = st.pop().unwrap()
            var r = 0
            if tok == "+":
                r = a.wrapping_add(b)
            elif tok == "-":
                r = a.wrapping_sub(b)
            elif tok == "*":
                r = a.wrapping_mul(b)
            else:
                if b == 0:
                    return "error: division by zero"
                if b == -1:
                    if tok == "/":
                        r = a.wrapping_neg()
                    else:
                        r = 0
                elif tok == "/":
                    r = a / b
                else:
                    r = a % b
            st.append(r)
        else:
            return f"error: bad token {tok}"
    if len(st) != 1:
        return f"error: stack has {len(st)} items"
    return f"{st[0]}"

def main() throws ValueError:
    """Read stdin, evaluate each line, print results.

    throws ValueError: at least one line produced an error (exit code 1).
    """
    text = read_file("/dev/stdin").unwrap()
    lines = text.split("\n")
    var failed = false
    var i = 0
    while i < len(lines) - 1:
        out = eval_line(lines[i])
        if out.starts_with("error"):
            failed = true
        print(out)
        i += 1
    if failed:
        raise ValueError("some lines failed")
```