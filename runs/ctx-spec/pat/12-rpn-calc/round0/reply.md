```pat
"""RPN calculator with per-line errors."""

def is_int(t: str) -> bool:
    """Tell whether a token is an integer literal.

    t: the token.
    returns: true for an optional minus then one or more digits.
    """
    var n = t.byte_len()
    var start = 0
    if n > 0 and t.byte(0) == 45:
        start = 1
    if start >= n:
        return false
    for i in range(start, n):
        c = t.byte(i)
        if c < 48 or c > 57:
            return false
    return true

def eval_line(line: str) -> str:
    """Evaluate one RPN expression.

    line: the expression text.
    returns: the result or the error message.
    """
    var st: list[int] = []
    for t in line.split(" "):
        if t == "":
            continue
        if is_int(t):
            st.append(t.parse_int().unwrap())
        elif t == "dup":
            if len(st) < 1:
                return "error: stack underflow"
            var x = st[len(st) - 1]
            st.append(x)
        elif t == "drop":
            if len(st) < 1:
                return "error: stack underflow"
            st.pop().unwrap()
        elif t == "swap":
            if len(st) < 2:
                return "error: stack underflow"
            var b = st.pop().unwrap()
            var a = st.pop().unwrap()
            st.append(b)
            st.append(a)
        elif t == "+" or t == "-" or t == "*" or t == "/" or t == "%":
            if len(st) < 2:
                return "error: stack underflow"
            var b = st.pop().unwrap()
            var a = st.pop().unwrap()
            if t == "+":
                st.append(a + b)
            elif t == "-":
                st.append(a - b)
            elif t == "*":
                st.append(a * b)
            else:
                if b == 0:
                    return "error: division by zero"
                if t == "/":
                    st.append(a / b)
                else:
                    st.append(a % b)
        else:
            return f"error: bad token {t}"
    if len(st) == 1:
        return f"{st[0]}"
    return f"error: stack has {len(st)} items"

def main() -> int:
    """Read stdin, evaluate each line, print results.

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