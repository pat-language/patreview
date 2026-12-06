The compiler rejected `st.append(st[len(st) - 1])` because the call mutably borrows `st` while its own argument still reads it. `st.swap(len(st) - 1, len(st) - 2)` has the same problem. I now read the length and the top value into locals before calling the mutating method, and I added the missing `throws` line to `main`'s docstring. I haven't compiled this version.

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
            st.append(tok.parse_int().unwrap())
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