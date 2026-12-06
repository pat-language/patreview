"""Brace-language re-indenter."""

KEYWORDS = ["if", "else", "while", "for", "do", "return", "switch", "case"]
OPS2 = ["==", "!=", "<=", ">=", "&&", "||", "++", "--", "+=", "-=", "*=", "/=", "%=", "<<", ">>", "->"]
OPS1 = "+-*/%=<>!&|^~?:.(){}[];,"

def is_letter(c: char) -> bool:
    """Letter or underscore test.

    c: the char.
    returns: true for a word start.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'

def is_digit(c: char) -> bool:
    """Digit test.

    c: the char.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def fail(l: int, c: int, msg: str):
    """Print an error and exit 1.

    l: line.
    c: column.
    msg: message.
    """
    print(f"error at {l}:{c}: {msg}")
    exit(1)

def main() throws IoError:
    """Read stdin and print the re-indented source.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    cs = list(text)
    n = len(cs)
    var kinds: list[int] = []
    var texts: list[str] = []
    var slines: list[int] = []
    var elines: list[int] = []
    var tops: list[str] = []
    var stack: list[char] = []
    var spl: list[int] = []
    var spc: list[int] = []
    var i = 0
    var line = 1
    var ls = 0
    while i < n:
        c = cs[i]
        if c == ' ':
            i += 1
            continue
        if c == '\n':
            line += 1
            i += 1
            ls = i
            continue
        col = i - ls + 1
        start = i
        sl = line
        var kind = 6
        if c == '/' and i + 1 < n and cs[i + 1] == '/':
            kind = 0
            while i < n and cs[i] != '\n':
                i += 1
        elif c == '/' and i + 1 < n and cs[i + 1] == '*':
            kind = 1
            i += 2
            var closed = false
            while i < n:
                if cs[i] == '*' and i + 1 < n and cs[i + 1] == '/':
                    i += 2
                    closed = true
                    break
                if cs[i] == '\n':
                    line += 1
                    ls = i + 1
                i += 1
            if not closed:
                fail(sl, col, "unterminated comment")
        elif c == '"':
            kind = 2
            i += 1
            var closed = false
            while i < n:
                d = cs[i]
                if d == '\n':
                    break
                if d == '\\':
                    if i + 1 >= n or cs[i + 1] == '\n':
                        break
                    i += 2
                    continue
                if d == '"':
                    i += 1
                    closed = true
                    break
                i += 1
            if not closed:
                fail(sl, col, "unterminated string")
        elif is_letter(c):
            while i < n and (is_letter(cs[i]) or is_digit(cs[i])):
                i += 1
            w = text[start:i]
            kind = 4
            if w in KEYWORDS:
                kind = 3
        elif is_digit(c):
            kind = 5
            while i < n and is_digit(cs[i]):
                i += 1
        else:
            var done = false
            if i + 1 < n:
                two = text[i:i + 2]
                if two in OPS2:
                    i += 2
                    done = true
            if not done:
                if OPS1.contains(str(c)):
                    i += 1
                else:
                    fail(sl, col, f"unexpected character '{c}'")
            if c == '(' or c == '[' or c == '{':
                stack.append(c)
                spl.append(sl)
                spc.append(col)
            elif c == ')' or c == ']' or c == '}':
                var want = '('
                if c == ']':
                    want = '['
                if c == '}':
                    want = '{'
                if len(stack) == 0 or stack[len(stack) - 1] != want:
                    fail(sl, col, f"unexpected '{c}'")
                stack.pop()
                spl.pop()
                spc.pop()
        kinds.append(kind)
        texts.append(text[start:i])
        slines.append(sl)
        elines.append(line)
        if len(stack) > 0:
            tops.append(str(stack[len(stack) - 1]))
        else:
            tops.append("")
    if len(stack) > 0:
        k = len(stack) - 1
        fail(spl[k], spc[k], f"unclosed '{stack[k]}'")
    m = len(kinds)
    # classification
    var oend: list[bool] = []
    var unary: list[bool] = []
    var postfix: list[bool] = []
    var prev_end = false
    var have_prev = false
    for j in range(m):
        t = texts[j]
        k = kinds[j]
        var un = false
        var pf = false
        var oe = false
        if k <= 1:
            oend.append(false)
            unary.append(false)
            postfix.append(false)
            continue
        if k == 6:
            if t == "++" or t == "--":
                if have_prev and prev_end:
                    pf = true
                else:
                    un = true
            elif t == "+" or t == "-" or t == "*" or t == "&":
                if not (have_prev and prev_end):
                    un = true
            elif t == "!" or t == "~":
                un = true
        if k == 4 or k == 5 or k == 2 or t == ")" or t == "]" or pf:
            oe = true
        oend.append(oe)
        unary.append(un)
        postfix.append(pf)
        prev_end = oe
        have_prev = true
    var out: list[str] = []
    var cur = ""
    var depth = 0
    var brk = true
    var pidx = -1
    var first = true
    for j in range(m):
        t = texts[j]
        k = kinds[j]
        var newline = false
        if k <= 1:
            trailing = j > 0 and elines[j - 1] == slines[j]
            if not trailing:
                newline = true
            if first:
                newline = true
            if newline:
                if not first:
                    out.append(cur)
                cur = format("", f"<{4 * depth}") + t
            else:
                cur += " " + t
            if k == 0 or not trailing:
                brk = true
        else:
            if t == "}":
                depth -= 1
            if t == "}" or brk or first:
                if not first:
                    out.append(cur)
                cur = format("", f"<{4 * depth}") + t
            else:
                var sp = true
                pk = kinds[pidx]
                pt = texts[pidx]
                if pk > 1:
                    if t == ";" or t == "," or t == ")" or t == "]" or t == "." or t == "->" or postfix[j]:
                        sp = false
                    elif pt == "(" or pt == "[" or pt == "." or pt == "->" or unary[pidx]:
                        sp = false
                    elif (t == "(" or t == "[") and (pk == 4 or pt == ")" or pt == "]"):
                        sp = false
                if sp:
                    cur += " "
                cur += t
            brk = false
            if t == "{" and k == 6:
                depth += 1
                brk = true
            elif t == ";" and k == 6:
                brk = true
                if tops[j] == "(" or tops[j] == "[":
                    brk = false
            elif t == "}" and k == 6:
                brk = true
                if j + 1 < m:
                    nt = texts[j + 1]
                    nk = kinds[j + 1]
                    if nk == 3 and nt == "else":
                        brk = false
                    elif nk == 6 and (nt == ";" or nt == "," or nt == ")"):
                        brk = false
        first = false
        pidx = j
    if not first:
        out.append(cur)
    for l in out:
        print(l)
