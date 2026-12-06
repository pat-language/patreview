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
            if len(st) < 1:
                return "error: stack underflow"
            st.append(st[len(st) - 1])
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
            b = st[len(st) - 1]
            a = st[len(st) - 2]
            st.pop()
            st.pop()
            var r = 0
            if tok == "+":
                r = a + b
            elif tok == "-":
                r = a - b
            elif tok == "*":
                r = a * b
            else:
                if b == 0:
                    return "error: division by zero"
                if tok == "/":
                    r = a / b
                else:
                    r = a - b * (a / b)
            st.append(r)
        elif is_int(tok):
            st.append(tok.parse_int().unwrap())
        else:
            return f"error: bad token {tok}"
    if len(st) != 1:
        return f"error: stack has {len(st)} items"
    return f"{st[0]}"

def main() throws RpnError:
    """Read stdin, evaluate each line, print results.

    throws RpnError: some line produced an error (exit code 1).
    """
    var text = read_file("/dev/stdin").unwrap_or("")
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