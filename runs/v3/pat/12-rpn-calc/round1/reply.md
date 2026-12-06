The panic was an integer overflow in the arithmetic. I couldn't run it, so I'm assuming the failing line has an intermediate value that overflows 64 bits even though the spec says values fit. This version uses wrapping `+`, `-` and `*`, and handles division by `-1` separately so the smallest value divided by `-1` cannot panic. It is untested.

```pat
"""RPN calculator with per-line errors."""

def is_int(t: str) -> bool:
    """Tell whether a token is an integer literal.

    t: the token.
    returns: true for an optional minus then digits.
    """
    n = t.byte_len()
    var i = 0
    if n > 0 and t.byte(0) == 45:
        i = 1
    if i >= n:
        return false
    while i < n:
        c = t.byte(i)
        if c < 48 or c > 57:
            return false
        i += 1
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
            st.append(t.parse_int().unwrap_or(0))
        elif t == "dup":
            if len(st) < 1:
                return "error: stack underflow"
            st.append(st[len(st) - 1])
        elif t == "drop":
            if len(st) < 1:
                return "error: stack underflow"
            st.pop()
        elif t == "swap":
            if len(st) < 2:
                return "error: stack underflow"
            st.swap(len(st) - 1, len(st) - 2)
        elif t == "+" or t == "-" or t == "*" or t == "/" or t == "%":
            if len(st) < 2:
                return "error: stack underflow"
            b = st.pop().unwrap()
            a = st.pop().unwrap()
            if t == "+":
                st.append(a.wrapping_add(b))
            elif t == "-":
                st.append(a.wrapping_sub(b))
            elif t == "*":
                st.append(a.wrapping_mul(b))
            else:
                if b == 0:
                    return "error: division by zero"
                if t == "/":
                    if b == -1:
                        st.append(a.wrapping_neg())
                    else:
                        st.append(a / b)
                else:
                    if b == -1:
                        st.append(0)
                    else:
                        st.append(a % b)
        else:
            return f"error: bad token {t}"
    if len(st) == 1:
        return f"{st[0]}"
    return f"error: stack has {len(st)} items"

def main() -> int:
    """Read stdin and evaluate each line.

    returns: 0 if no line errored, else 1.
    """
    text = read_file("/dev/stdin").unwrap_or("")
    parts = text.split("\n")
    var code = 0
    for i in range(len(parts) - 1):
        out = eval_line(parts[i])
        if out.starts_with("error"):
            code = 1
        print(out)
    return code
```