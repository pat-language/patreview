The panic was an integer overflow, most likely from the extreme 64-bit values the spec allows. `a / b` with `a` = the smallest 64-bit integer and `b` = -1 panics, and so does `a - b * (a / b)` at the same point. Likewise, `parse_int().unwrap()` would panic on a literal like `-9223372036854775808` if it fails to parse. I now parse integers by hand, accumulating negatively so the smallest value fits. `+`, `-` and `*` use wrapping arithmetic, and `b == -1` is special-cased for `/` and `%`. I have not run this, so which of these caused the overflow is a diagnosis, not a confirmed one.

```pat
"""RPN calculator with per-line errors."""

class RpnError:
    """Signals that at least one line failed."""

    @trait(Error)
    def message(self) -> str:
        """The error text.

        returns: the message.
        """
        return "some lines had errors"

def is_int(tok: str) -> bool:
    """Tell whether a token is a valid integer.

    tok: the token, non-empty.
    returns: true for an optional minus then digits.
    """
    var start = 0
    if tok[0] == '-':
        start = 1
    if len(tok) == start:
        return false
    for i in range(start, len(tok)):
        c = tok[i]
        if c < '0' or c > '9':
            return false
    return true

def parse_tok(tok: str) -> int:
    """Parse a valid integer token without overflow panics.

    tok: a token accepted by is_int.
    returns: its value (wrapping beyond 64 bits).
    """
    var neg = false
    var start = 0
    if tok[0] == '-':
        neg = true
        start = 1
    var v = 0
    for i in range(start, len(tok)):
        d = "0123456789".find(str(tok[i]))
        v = v.wrapping_mul(10).wrapping_sub(d)
    if neg:
        return v
    return v.wrapping_neg()

def eval_line(line: str) -> str:
    """Evaluate one RPN line.

    line: the expression.
    returns: the result text or an error message.
    """
    var st: list[int] = []
    for tok in line.split(" "):
        if len(tok) == 0:
            continue
        if tok == "dup":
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
            i = n - 1
            j = n - 2
            st.swap(i, j)
        elif tok == "+" or tok == "-" or tok == "*" or tok == "/" or tok == "%":
            n = len(st)
            if n < 2:
                return "error: stack underflow"
            b = st[n - 1]
            a = st[n - 2]
            st.pop()
            st.pop()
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
        elif is_int(tok):
            v = parse_tok(tok)
            st.append(v)
        else:
            return f"error: bad token {tok}"
    if len(st) != 1:
        return f"error: stack has {len(st)} items"
    return f"{st[0]}"

def main() throws RpnError:
    """Read stdin, evaluate each line, print results.

    throws RpnError: some line produced an error (exit code 1).
    """
    var text = read_file("/dev/stdin").unwrap()
    if len(text) == 0:
        return
    parts = text.split("\n")
    var n = len(parts)
    if text.ends_with("\n"):
        n = n - 1
    var bad = false
    for i in range(n):
        out = eval_line(parts[i])
        if out.starts_with("error"):
            bad = true
        print(out)
    if bad:
        raise RpnError()
```