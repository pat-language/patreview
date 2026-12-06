```pat
"""Brace-language re-indenter."""

from std.fs import read_file
from std.io import exit

def is_letter(c: char) -> bool:
    """Tell whether a character is a letter or underscore.

    c: the character.
    returns: true for A-Z, a-z and _.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'

def is_digit(c: char) -> bool:
    """Tell whether a character is a digit.

    c: the character.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def fail(line: int, col: int, msg: str):
    """Print an error line and exit.

    line: the line.
    col: the column.
    msg: the message.
    """
    print(f"error at {line}:{col}: {msg}")
    exit(1)

def partner(c: char) -> char:
    """The opening bracket of a closing one.

    c: a closing bracket.
    returns: its opening bracket.
    """
    if c == ')':
        return '('
    if c == ']':
        return '['
    return '{'

def main():
    """Read source on stdin and print it re-indented."""
    var src = read_file("/dev/stdin").unwrap_or("")
    var cs: list[char] = list(src)
    n = len(cs)
    var ln: list[int] = []
    var cl: list[int] = []
    var l = 1
    var cc = 1
    for ch in cs:
        ln.append(l)
        cl.append(cc)
        if ch == '\n':
            l += 1
            cc = 1
        else:
            cc += 1
    var ops2 = ["==", "!=", "<=", ">=", "&&", "||", "++", "--", "+=", "-=", "*=", "/=", "%=", "<<", ">>", "->"]
    ops1 = "+-*/%=<>!&|^~?:.(){}[];,"
    var kinds: list[int] = []
    var texts: list[str] = []
    var nls: list[bool] = []
    var ostk: list[char] = []
    var oline: list[int] = []
    var ocol: list[int] = []
    var i = 0
    var nl = false
    while i < n:
        c = cs[i]
        if c == ' ':
            i += 1
            continue
        if c == '\n':
            nl = true
            i += 1
            continue
        var kind = 6
        var j = i
        if c == '/' and i + 1 < n and cs[i + 1] == '/':
            kind = 0
            while j < n and cs[j] != '\n':
                j += 1
        elif c == '/' and i + 1 < n and cs[i + 1] == '*':
            kind = 1
            j = i + 2
            var found = false
            while j + 1 < n:
                if cs[j] == '*' and cs[j + 1] == '/':
                    found = true
                    break
                j += 1
            if not found:
                fail(ln[i], cl[i], "unterminated comment")
            j += 2
        elif c == '"':
            kind = 5
            j = i + 1
            var closed = false
            while j < n:
                d = cs[j]
                if d == '\n':
                    break
                if d == '\\':
                    if j + 1 >= n or cs[j + 1] == '\n':
                        break
                    j += 2
                    continue
                if d == '"':
                    closed = true
                    j += 1
                    break
                j += 1
            if not closed:
                fail(ln[i], cl[i], "unterminated string")
        elif is_letter(c):
            kind = 3
            while j < n and (is_letter(cs[j]) or is_digit(cs[j])):
                j += 1
            w = src[i:j]
            if w in ["if", "else", "while", "for", "do", "return", "switch", "case"]:
                kind = 2
        elif is_digit(c):
            kind = 4
            while j < n and is_digit(cs[j]):
                j += 1
        else:
            kind = 6
            var done = false
            if i + 1 < n:
                two = str(c) + str(cs[i + 1])
                if two in ops2:
                    j = i + 2
                    done = true
            if not done:
                if ops1.contains(str(c)):
                    j = i + 1
                else:
                    fail(ln[i], cl[i], f"unexpected character '{c}'")
            if j == i + 1:
                if c == '(' or c == '[' or c == '{':
                    ostk.append(c)
                    oline.append(ln[i])
                    ocol.append(cl[i])
                elif c == ')' or c == ']' or c == '}':
                    if len(ostk) == 0 or ostk[len(ostk) - 1] != partner(c):
                        fail(ln[i], cl[i], f"unexpected '{c}'")
                    ostk.pop()
                    oline.pop()
                    ocol.pop()
        kinds.append(kind)
        texts.append(src[i:j])
        nls.append(nl)
        nl = false
        i = j
    if len(ostk) > 0:
        k = len(ostk) - 1
        t = ostk[k]
        fail(oline[k], ocol[k], f"unclosed '{t}'")
    # layout
    var out: list[str] = []
    var cur = ""
    var started = false
    var depth = 0
    var brk = true
    var have_prev = false
    var pc_end = false
    var lstk: list[char] = []
    var p_comment = false
    var p_unary = false
    var p_text = ""
    var p_kind = 0
    m = len(kinds)
    for k in range(m):
        kind = kinds[k]
        text = texts[k]
        if kind <= 1:
            trailing = k > 0 and not nls[k]
            if trailing:
                cur = cur + " " + text
            else:
                if started:
                    out.append(cur)
                var ind = ""
                for q in range(depth):
                    ind = ind + "    "
                cur = ind + text
                started = true
            if kind == 0 or not trailing:
                brk = true
            p_comment = true
            p_unary = false
            p_text = text
            p_kind = kind
            continue
        var unary = false
        var postfix = false
        if kind == 6:
            if text == "++" or text == "--":
                postfix = have_prev and pc_end
                unary = not postfix
            elif text == "+" or text == "-" or text == "*" or text == "&":
                unary = not (have_prev and pc_end)
            elif text == "!" or text == "~":
                unary = true
        if text == "}":
            depth -= 1
        var newline = text == "}" or brk or k == 0 or not started
        if newline:
            if started:
                out.append(cur)
            var ind2 = ""
            for q in range(depth):
                ind2 = ind2 + "    "
            cur = ind2 + text
            started = true
        else:
            var nospace = false
            if not p_comment:
                if kind == 6 and (text == ";" or text == "," or text == ")" or text == "]" or text == "." or text == "->" or postfix):
                    nospace = true
                elif p_kind == 6 and (p_text == "(" or p_text == "[" or p_text == "." or p_text == "->" or p_unary):
                    nospace = true
                elif kind == 6 and (text == "(" or text == "[") and (p_kind == 3 or (p_kind == 6 and (p_text == ")" or p_text == "]"))):
                    nospace = true
            if nospace:
                cur = cur + text
            else:
                cur = cur + " " + text
        brk = false
        if kind == 6:
            if text == "(" or text == "[" or text == "{":
                lstk.append(text[0])
            elif text == ")" or text == "]" or text == "}":
                lstk.pop()
            if text == "{":
                depth += 1
                brk = true
            elif text == ";":
                brk = true
                if len(lstk) > 0:
                    top = lstk[len(lstk) - 1]
                    if top == '(' or top == '[':
                        brk = false
            elif text == "}":
                brk = true
                if k + 1 < m:
                    nx = texts[k + 1]
                    if nx == "else" or nx == ";" or nx == "," or nx == ")":
                        brk = false
        have_prev = true
        pc_end = kind == 3 or kind == 4 or kind == 5 or (kind == 6 and (text == ")" or text == "]" or postfix))
        p_comment = false
        p_unary = unary
        p_text = text
        p_kind = kind
    if started:
        out.append(cur)
    for line in out:
        print(line)
```