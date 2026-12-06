```pat
"""Evaluate one integer RPN expression per input line."""

def is_int(t: str) -> bool:
    """Check whether a token is an integer literal.

    t: the non-empty token.
    returns: true if it is an optional minus then digits.
    """
    n = len(t)
    var start = 0
    if t[0] == '-':
        start = 1
    if start >= n:
        return false
    for i in range(start, n):
        c = t[i]
        if not (c >= '0' and c <= '9'):
            return false
    return true

def eval_line(line: str) -> str:
    """Evaluate one expression.

    line: the expression text.
    returns: the output line.
    """
    var st: list[int] = []
    for t in line.split(" "):
        if t == "":
            continue
        if t == "dup":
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
            b = st[len(st) - 1]
            a = st[len(st) - 2]
            if (t == "/" or t == "%") and b == 0:
                return "error: division by zero"
            st.pop()
            st.pop()
            var r = 0
            if t == "+":
                r = a + b
            elif t == "-":
                r = a - b
            elif t == "*":
                r = a * b
            elif t == "/":
                r = a / b
            else:
                r = a % b
            st.append(r)
        elif is_int(t):
            st.append(t.parse_int().unwrap())
        else:
            return f"error: bad token {t}"
    if len(st) == 1:
        return f"{st[0]}"
    return f"error: stack has {len(st)} items"

def main() throws IoError:
    """Read stdin and evaluate each line.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var code = 0
    for line in lines:
        r = eval_line(line)
        if r.starts_with("error"):
            code = 1
        print(r)
    if code != 0:
        exit(code)
```