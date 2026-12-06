The panic is `RuntimeError: integer overflow`, so some line overflows 64-bit arithmetic. I couldn't see which line, so I haven't confirmed that is the cause. This version uses wrapping arithmetic for `+ - *`, for `/` and `%` (the `-1` divisor case), and for parsing literals. I haven't compiled or run it.

```pat
"""RPN calculator with per-line errors."""

def is_int(tok: str) -> bool:
    """Tell whether a token is an integer literal.

    tok: the token, non-empty.
    returns: true for an optional minus then digits.
    """
    var i = 0
    if tok[0] == '-':
        i = 1
    if len(tok) == i:
        return false
    for c in tok.slice(i, len(tok)):
        if c < '0' or c > '9':
            return false
    return true

def parse_wrapping(tok: str) -> int:
    """Parse an integer literal, wrapping at 64 bits.

    tok: a valid integer token.
    returns: its value.
    """
    var neg = false
    var s = tok
    if tok[0] == '-':
        neg = true
        s = tok.slice(1, len(tok))
    var v = 0
    for c in s:
        var d = int(c) - 48
        v = v.wrapping_mul(10).wrapping_add(d)
    if neg:
        return v.wrapping_neg()
    return v

def eval_line(line: str) -> str:
    """Evaluate one RPN line.

    line: the expression.
    returns: the result or the error message.
    """
    var st: list[int] = []
    for tok in line.split(" "):
        if len(tok) == 0:
            continue
        if tok == "dup":
            if len(st) < 1:
                return "error: stack underflow"
            var t = st[len(st) - 1]
            st.append(t)
        elif tok == "drop":
            if len(st) < 1:
                return "error: stack underflow"
            st.pop()
        elif tok == "swap":
            if len(st) < 2:
                return "error: stack underflow"
            st.swap(len(st) - 1, len(st) - 2)
        elif tok == "+" or tok == "-" or tok == "*" or tok == "/" or tok == "%":
            if len(st) < 2:
                return "error: stack underflow"
            var b = st.pop().unwrap()
            var a = st.pop().unwrap()
            if tok == "+":
                st.append(a.wrapping_add(b))
            elif tok == "-":
                st.append(a.wrapping_sub(b))
            elif tok == "*":
                st.append(a.wrapping_mul(b))
            else:
                if b == 0:
                    return "error: division by zero"
                if tok == "/":
                    if b == -1:
                        st.append(a.wrapping_neg())
                    else:
                        st.append(a / b)
                else:
                    if b == -1:
                        st.append(0)
                    else:
                        st.append(a % b)
        elif is_int(tok):
            st.append(parse_wrapping(tok))
        else:
            return f"error: bad token {tok}"
    if len(st) != 1:
        return f"error: stack has {len(st)} items"
    return f"{st[0]}"

def main() -> int:
    """Read stdin, evaluate each line, print results.

    returns: 0 if no line errored, else 1.
    """
    var f = open("/dev/stdin", "r").unwrap()
    var text = f.read().unwrap_or("")
    var lines = text.split("\n")
    var code = 0
    for i in range(len(lines) - 1):
        var out = eval_line(lines[i])
        if out.starts_with("error"):
            code = 1
        print(out)
    return code
```