import sys

KEYWORDS = {"if", "else", "while", "for", "do", "return", "switch", "case"}
OPERATORS = sorted(
    ["==", "!=", "<=", ">=", "&&", "||", "++", "--", "+=", "-=", "*=", "/=", "%=", "<<", ">>", "->",
     "+", "-", "*", "/", "%", "=", "<", ">", "!", "&", "|", "^", "~", "?", ":", ".",
     "(", ")", "{", "}", "[", "]", ";", ","], key=len, reverse=True)
CLOSING = {")": "(", "]": "[", "}": "{"}


class LexError(Exception):
    pass


class Token:
    def __init__(self, kind, text, newline_before):
        self.kind = kind            # "word", "int", "string", "comment", or "op"
        self.text = text
        self.newline_before = newline_before  # a newline separates it from the previous token
        self.unary = False
        self.postfix = False

    def is_keyword(self):
        return self.kind == "word" and self.text in KEYWORDS


def tokenize(src):
    tokens, stack = [], []
    i, line, col = 0, 1, 1
    newline = False

    def advance(n):
        nonlocal i, line, col
        for c in src[i:i + n]:
            if c == "\n":
                line, col = line + 1, 1
            else:
                col += 1
        i += n

    while i < len(src):
        c = src[i]
        where = f"{line}:{col}"
        if c in " \n":
            newline = newline or c == "\n"
            advance(1)
            continue
        if src.startswith("//", i):
            j = src.find("\n", i)
            j = len(src) if j < 0 else j
            kind = "comment"
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            if j < 0:
                raise LexError(f"error at {where}: unterminated comment")
            j += 2
            kind = "comment"
        elif c == '"':
            j = i + 1
            while j < len(src) and src[j] not in '"\n':
                j += 2 if src[j] == "\\" and j + 1 < len(src) and src[j + 1] != "\n" else 1
            if j >= len(src) or src[j] != '"':
                raise LexError(f"error at {where}: unterminated string")
            j += 1
            kind = "string"
        elif c.isalpha() or c == "_" or c.isdigit():
            j = i
            if c.isdigit():
                while j < len(src) and src[j].isdigit():
                    j += 1
            else:
                while j < len(src) and (src[j].isalnum() or src[j] == "_"):
                    j += 1
            kind = "int" if c.isdigit() else "word"
        else:
            op = next((op for op in OPERATORS if src.startswith(op, i)), None)
            if op is None:
                raise LexError(f"error at {where}: unexpected character '{c}'")
            j = i + len(op)
            kind = "op"
            if op in "([{":
                stack.append((op, where))
            elif op in CLOSING:
                if not stack or stack[-1][0] != CLOSING[op]:
                    raise LexError(f"error at {where}: unexpected '{op}'")
                stack.pop()
        tokens.append(Token(kind, src[i:j], newline))
        newline = False
        advance(j - i)
    if stack:
        op, where = stack[-1]
        raise LexError(f"error at {where}: unclosed '{op}'")
    return tokens


def layout(tokens):
    lines = []          # each line: [indent, tokens]
    depth = 0
    brackets = []       # the open ( [ { so far
    need_newline = True
    prev_end = False    # the previous code token is an operand end

    for k, tok in enumerate(tokens):
        nxt = tokens[k + 1] if k + 1 < len(tokens) else None
        if tok.kind == "comment":
            if lines and not tok.newline_before:
                lines[-1][1].append(tok)
            else:
                lines.append([depth, [tok]])
                need_newline = True
            if tok.text.startswith("//"):
                need_newline = True
            continue
        t = tok.text
        if tok.kind == "op" and t in ("+", "-", "*", "&", "++", "--"):
            tok.unary = not prev_end
            tok.postfix = t in ("++", "--") and prev_end
        elif tok.kind == "op" and t in ("!", "~"):
            tok.unary = True
        if t == "}":
            depth -= 1
        if t == "}" or need_newline:
            lines.append([depth, [tok]])
        else:
            lines[-1][1].append(tok)
        need_newline = False
        if t in ("(", "[", "{"):
            brackets.append(t)
        elif t in (")", "]", "}"):
            brackets.pop()
        if t == "{":
            depth += 1
            need_newline = True
        elif t == ";":
            need_newline = not brackets or brackets[-1] == "{"
        elif t == "}":
            need_newline = nxt is None or nxt.text not in ("else", ";", ",", ")")
        prev_end = (tok.kind in ("int", "string") or (tok.kind == "word" and not tok.is_keyword())
                    or t in (")", "]") or tok.postfix)
    return lines


def spaced(p, t):
    """Whether one space separates token p from the following token t on a line."""
    if p.kind == "comment" or t.kind == "comment":
        return True
    if t.text in (";", ",", ")", "]", ".", "->") or t.postfix:
        return False
    if p.text in ("(", "[", ".", "->") or p.unary:
        return False
    if t.text in ("(", "[") and ((p.kind == "word" and not p.is_keyword()) or p.text in (")", "]")):
        return False
    return True


def render(lines):
    out = []
    for indent, toks in lines:
        text = toks[0].text
        for p, t in zip(toks, toks[1:]):
            text += (" " if spaced(p, t) else "") + t.text
        out.append("    " * indent + text + "\n")
    return "".join(out)


def main():
    src = sys.stdin.read()
    try:
        tokens = tokenize(src)
    except LexError as e:
        print(e)
        sys.exit(1)
    sys.stdout.write(render(layout(tokens)))


if __name__ == "__main__":
    main()
