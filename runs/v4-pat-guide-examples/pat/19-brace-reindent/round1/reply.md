The bug was in the spacing rule for tokens after `(`, `[`, `.` and `->`. I had required the next token to be an operator, so `( a)` and `p-> next` kept their space. The rule now looks only at the previous token, so those cases come out as `(a)` and `p->next`. I couldn't run it, so I haven't checked the fix against the test.

```pat
"""Re-indent a brace-language source read from stdin into a canonical layout."""

def fail(line: int, col: int, msg: str):
    """Print an error line and exit with status 1.

    line: the line number.
    col: the column number.
    msg: the message.
    """
    print(f"error at {line}:{col}: {msg}")
    exit(1)

def is_letter(c: char) -> bool:
    """Whether c is a letter or underscore.

    c: the char.
    returns: true for A-Z, a-z, _.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'

def is_digit(c: char) -> bool:
    """Whether c is a digit.

    c: the char.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def opener(c: char) -> char:
    """The opening bracket for a closing one.

    c: a closing bracket.
    returns: its opener.
    """
    if c == ')':
        return '('
    if c == ']':
        return '['
    return '{'

def main() throws IoError:
    """Tokenize and print the canonical layout.

    throws IoError: stdin cannot be read.
    """
    s = read_file("/dev/stdin")?
    cs = list(s)
    n = len(cs)
    kws = ["if", "else", "while", "for", "do", "return", "switch", "case"]
    two_ops = ["==", "!=", "<=", ">=", "&&", "||", "++", "--", "+=", "-=", "*=", "/=", "%=", "<<", ">>", "->"]
    singles = "+-*/%=<>!&|^~?:.(){}[];,"
    var kinds: list[int] = []
    var texts: list[str] = []
    var slines: list[int] = []
    var elines: list[int] = []
    var inner: list[char] = []
    var bst: list[char] = []
    var bl: list[int] = []
    var bc: list[int] = []
    var i = 0
    var line = 1
    var ls = 0
    var tk = 0
    var tend = 0
    while i < n:
        c = cs[i]
        if c == '\n':
            line += 1
            ls = i + 1
            i += 1
            continue
        if c == ' ':
            i += 1
            continue
        startline = line
        startcol = i - ls + 1
        if c == '/' and i + 1 < n and cs[i + 1] == '/':
            var j = i
            while j < n and cs[j] != '\n':
                j += 1
            tk = 0
            tend = j
        elif c == '/' and i + 1 < n and cs[i + 1] == '*':
            var j = i + 2
            var found = false
            while j + 1 < n:
                if cs[j] == '*' and cs[j + 1] == '/':
                    found = true
                    break
                j += 1
            if not found:
                fail(startline, startcol, "unterminated comment")
            tend = j + 2
            for k in range(i, tend):
                if cs[k] == '\n':
                    line += 1
                    ls = k + 1
            tk = 1
        elif c == '"':
            var j = i + 1
            var done = false
            while not done:
                if j >= n or cs[j] == '\n':
                    fail(startline, startcol, "unterminated string")
                if cs[j] == '\\':
                    if j + 1 >= n or cs[j + 1] == '\n':
                        fail(startline, startcol, "unterminated string")
                    j += 2
                elif cs[j] == '"':
                    done = true
                else:
                    j += 1
            tend = j + 1
            tk = 5
        elif is_letter(c):
            var j = i
            while j < n and (is_letter(cs[j]) or is_digit(cs[j])):
                j += 1
            tend = j
            if kws.contains(s[i:j]):
                tk = 2
            else:
                tk = 3
        elif is_digit(c):
            var j = i
            while j < n and is_digit(cs[j]):
                j += 1
            tend = j
            tk = 4
        else:
            two = s[i:i + 2] if i + 1 < n else ""
            if two != "" and two_ops.contains(two):
                tend = i + 2
            elif singles.contains(str(c)):
                tend = i + 1
            else:
                fail(startline, startcol, f"unexpected character '{c}'")
            tk = 6
        txt = s[i:tend]
        if tk == 6:
            if c == '(' or c == '[' or c == '{':
                bst.append(c)
                bl.append(startline)
                bc.append(startcol)
            elif c == ')' or c == ']' or c == '}':
                if len(bst) == 0 or bst[len(bst) - 1] != opener(c):
                    fail(startline, startcol, f"unexpected '{c}'")
                bst.pop()
                bl.pop()
                bc.pop()
        kinds.append(tk)
        texts.append(txt)
        slines.append(startline)
        elines.append(line)
        if len(bst) > 0:
            inner.append(bst[len(bst) - 1])
        else:
            inner.append(' ')
        i = tend
    if len(bst) > 0:
        last = len(bst) - 1
        fail(bl[last], bc[last], f"unclosed '{bst[last]}'")

    m = len(kinds)
    var unary: list[bool] = []
    var postfix: list[bool] = []
    var have_prev = false
    var prev_end = false
    for k in range(m):
        kd = kinds[k]
        t = texts[k]
        var u = false
        var p = false
        if kd >= 2:
            if (t == "++" or t == "--") and have_prev and prev_end:
                p = true
            if kd == 6:
                if t == "+" or t == "-" or t == "*" or t == "&":
                    u = not (have_prev and prev_end)
                elif t == "!" or t == "~":
                    u = true
                elif (t == "++" or t == "--") and not p:
                    u = true
            have_prev = true
            prev_end = kd == 3 or kd == 4 or kd == 5 or t == ")" or t == "]" or p
        unary.append(u)
        postfix.append(p)

    var out = ""
    var depth = 0
    var brk = true
    for k in range(m):
        kd = kinds[k]
        t = texts[k]
        if kd <= 1:
            var trailing = false
            if k > 0:
                trailing = slines[k] == elines[k - 1]
            if trailing:
                out += " " + t
            else:
                if out != "":
                    out += "\n"
                out += "".join([" " for _ in range(4 * depth)]) + t
            if kd == 0 or not trailing:
                brk = true
            continue
        if t == "}":
            depth -= 1
        if t == "}" or brk or k == 0:
            if out != "":
                out += "\n"
            out += "".join([" " for _ in range(4 * depth)]) + t
        else:
            pk = kinds[k - 1]
            pt = texts[k - 1]
            var nospace = false
            if pk >= 2:
                if t == ";" or t == "," or t == ")" or t == "]" or t == "." or t == "->" or postfix[k]:
                    nospace = true
                if pk == 6 and (pt == "(" or pt == "[" or pt == "." or pt == "->"):
                    nospace = true
                if unary[k - 1]:
                    nospace = true
                if (t == "(" or t == "[") and kd == 6:
                    if pk == 3 or (pk == 6 and (pt == ")" or pt == "]")):
                        nospace = true
            if nospace:
                out += t
            else:
                out += " " + t
        brk = false
        if t == "{" and kd == 6:
            depth += 1
            brk = true
        elif t == ";" and kd == 6:
            brk = not (inner[k] == '(' or inner[k] == '[')
        elif t == "}" and kd == 6:
            brk = true
            if k + 1 < m:
                nt = texts[k + 1]
                nk = kinds[k + 1]
                if nk >= 2 and (nt == "else" or nt == ";" or nt == "," or nt == ")"):
                    brk = false
    if out != "":
        print(out)
```