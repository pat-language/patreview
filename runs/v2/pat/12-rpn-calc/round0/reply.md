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
        elif is_int(tok):
            st.append(tok.parse_int().unwrap())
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