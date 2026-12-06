```pat
"""Evaluate one RPN expression per stdin line; print the result or an error for each."""

def is_int(tok: str) -> bool:
    """Check whether a token is an optional minus followed by digits.

    tok: the token.
    returns: true when it is an integer literal.
    """
    n = len(tok)
    var start = 0
    if n > 0 and tok[0] == '-':
        start = 1
    if start >= n:
        return false
    for i in range(start, n):
        c = tok[i]
        if c < '0' or c > '9':
            return false
    return true

def eval_line(text: str) -> str:
    """Evaluate one expression.

    text: the line.
    returns: the result as text, or an error message starting with `error`.
    """
    var stack: list[int] = []
    for tok in text.split(" "):
        if tok == "":
            continue
        if is_int(tok):
            stack.append(tok.parse_int().unwrap())
        elif tok == "+" or tok == "-" or tok == "*" or tok == "/" or tok == "%":
            n = len(stack)
            if n < 2:
                return "error: stack underflow"
            b = stack[n - 1]
            a = stack[n - 2]
            stack.pop()
            stack.pop()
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
            stack.append(r)
        elif tok == "dup":
            n = len(stack)
            if n < 1:
                return "error: stack underflow"
            stack.append(stack[n - 1])
        elif tok == "drop":
            if len(stack) < 1:
                return "error: stack underflow"
            stack.pop()
        elif tok == "swap":
            n = len(stack)
            if n < 2:
                return "error: stack underflow"
            x = stack[n - 1]
            y = stack[n - 2]
            stack.pop()
            stack.pop()
            stack.append(x)
            stack.append(y)
        else:
            return f"error: bad token {tok}"
    if len(stack) != 1:
        return f"error: stack has {len(stack)} items"
    return f"{stack[0]}"

def main() throws IoError:
    """Read stdin and evaluate every line; exit 1 if any line failed.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var bad = 0
    for line in lines:
        out = eval_line(line)
        if out.starts_with("error"):
            bad += 1
        print(out)
    if bad > 0:
        exit(1)
```