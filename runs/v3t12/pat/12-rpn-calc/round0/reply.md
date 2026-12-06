```pat
"""RPN calculator with per-line errors."""

def is_int(tok: str) -> bool:
    """Tell whether a token is an integer literal.

    tok: the token.
    returns: true for an optional minus then one or more digits.
    """
    var rest = tok
    if tok.starts_with("-"):
        rest = tok.slice(1, len(tok))
    if len(rest) == 0:
        return false
    for c in rest:
        if c < '0' or c > '9':
            return false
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
            var b = st.pop().unwrap()
            var a = st.pop().unwrap()
            if tok == "+":
                st.append(a + b)
            elif tok == "-":
                st.append(a - b)
            elif tok == "*":
                st.append(a * b)
            else:
                if b == 0:
                    return "error: division by zero"
                if tok == "/":
                    st.append(a / b)
                else:
                    st.append(a % b)
        else:
            return f"error: bad token {tok}"
    if len(st) != 1:
        return f"error: stack has {len(st)} items"
    return f"{st[0]}"

def main() -> int:
    """Read expressions from stdin and print each result.

    returns: 0 if no line errored, else 1.
    """
    var text = read_file("/dev/stdin").unwrap_or("")
    var parts = text.split("\n")
    var bad = false
    for i in range(len(parts) - 1):
        var r = eval_line(parts[i])
        if r.starts_with("error"):
            bad = true
        print(r)
    if bad:
        return 1
    return 0
```