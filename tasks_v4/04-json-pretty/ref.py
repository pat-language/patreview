import sys

WS = " \t\n"
ESCAPES = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
CANON = {'"': '\\"', "\\": "\\\\", "\b": "\\b", "\f": "\\f", "\n": "\\n", "\r": "\\r", "\t": "\\t"}
VALUE_START = '{["-0123456789tfn'


class JsonError(Exception):
    def __init__(self, pos, msg):
        self.pos = pos
        self.msg = msg


class Parser:
    def __init__(self, text):
        self.s = text
        self.i = 0

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else None

    def fail(self, msg, pos=None):
        pos = self.i if pos is None else pos
        if pos >= len(self.s):
            msg = "unexpected end of input"
        raise JsonError(pos, msg)

    def skip_ws(self):
        while self.i < len(self.s) and self.s[self.i] in WS:
            self.i += 1

    def value(self):
        self.skip_ws()
        c = self.peek()
        if c is None or c not in VALUE_START:
            self.fail("expected value")
        if c == "{":
            return self.obj()
        if c == "[":
            return self.arr()
        if c == '"':
            return ("str", self.string())
        if c in "tfn":
            word = {"t": "true", "f": "false", "n": "null"}[c]
            for ch in word:
                if self.peek() != ch:
                    self.fail("invalid literal")
                self.i += 1
            return ("lit", word)
        start = self.i
        if c == "-":
            self.i += 1
            if self.peek() is None or not self.peek().isdigit():
                self.fail("invalid number")
        if self.peek() == "0":
            self.i += 1
        else:
            while self.peek() is not None and self.peek().isdigit():
                self.i += 1
        if self.peek() is not None and self.peek() in ".eE0123456789":
            self.fail("invalid number")
        return ("num", self.s[start:self.i])

    def string(self):
        self.i += 1  # opening quote
        out = []
        while True:
            c = self.peek()
            if c is None:
                self.fail("")
            if c == '"':
                self.i += 1
                return "".join(out)
            if ord(c) < 32 or ord(c) == 127:
                self.fail("control character in string")
            if c == "\\":
                self.i += 1
                e = self.peek()
                if e is None:
                    self.fail("")
                if e not in ESCAPES:
                    self.fail("invalid escape")
                out.append(ESCAPES[e])
            else:
                out.append(c)
            self.i += 1

    def arr(self):
        self.i += 1
        items = []
        self.skip_ws()
        if self.peek() == "]":
            self.i += 1
            return ("arr", items)
        while True:
            items.append(self.value())
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
            elif c == "]":
                self.i += 1
                return ("arr", items)
            else:
                self.fail("expected ',' or ']'")

    def obj(self):
        self.i += 1
        members = {}
        self.skip_ws()
        if self.peek() == "}":
            self.i += 1
            return ("obj", members)
        while True:
            self.skip_ws()
            if self.peek() != '"':
                self.fail("expected key")
            kpos = self.i
            key = self.string()
            if key in members:
                raise JsonError(kpos, "duplicate key " + quote(key))
            self.skip_ws()
            if self.peek() != ":":
                self.fail("expected ':'")
            self.i += 1
            members[key] = self.value()
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
            elif c == "}":
                self.i += 1
                return ("obj", members)
            else:
                self.fail("expected ',' or '}'")

    def document(self):
        v = self.value()
        self.skip_ws()
        if self.peek() is not None:
            self.fail("trailing content")
        return v


def quote(s):
    return '"' + "".join(CANON.get(c, c) for c in s) + '"'


def scalar(v):
    return quote(v[1]) if v[0] == "str" else v[1]


def render(v, indent, out, prefix):
    """Append the lines of v; the first line starts with prefix, later ones are indented."""
    pad = "  " * indent
    kind = v[0]
    if kind not in ("arr", "obj"):
        out.append(pad + prefix + scalar(v))
        return
    items = v[1]
    if not items:
        out.append(pad + prefix + ("[]" if kind == "arr" else "{}"))
        return
    if kind == "arr" and all(x[0] not in ("arr", "obj") for x in items):
        out.append(pad + prefix + "[" + ", ".join(scalar(x) for x in items) + "]")
        return
    out.append(pad + prefix + ("[" if kind == "arr" else "{"))
    if kind == "arr":
        entries = [("", x) for x in items]
    else:
        entries = [(quote(k) + ": ", items[k]) for k in sorted(items)]
    for n, (p, x) in enumerate(entries):
        render(x, indent + 1, out, p)
        if n < len(entries) - 1:
            out[-1] += ","
    out.append(pad + ("]" if kind == "arr" else "}"))


def split_documents(text):
    """Split at separator lines; yield (chunk, line number of its first line)."""
    lines = text.split("\n")
    if lines[-1] == "":
        lines.pop()
    chunk, first = [], 1
    for no, line in enumerate(lines, 1):
        if line == "---":
            yield "".join(l + "\n" for l in chunk), first
            chunk, first = [], no + 1
        else:
            chunk.append(line)
    yield "".join(l + "\n" for l in chunk), first


def main():
    out = []
    failed = False
    for n, (text, first) in enumerate(split_documents(sys.stdin.read())):
        if n > 0:
            out.append("---")
        try:
            doc = Parser(text).document()
        except JsonError as e:
            line = first + text.count("\n", 0, e.pos)
            col = e.pos - (text.rfind("\n", 0, e.pos) + 1) + 1
            out.append(f"error at line {line}, column {col}: {e.msg}")
            failed = True
            continue
        render(doc, 0, out, "")
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(1 if failed else 0)


main()
