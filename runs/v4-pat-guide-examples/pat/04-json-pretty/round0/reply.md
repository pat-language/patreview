```pat
"""Validate a strict JSON subset and pretty-print each document of stdin."""

class PErr:
    """A parse error.

    pos: the character index in the document.
    msg: the message.
    """
    pos: int
    msg: str

    @trait(Error)
    def message(self) -> str:
        """The report.

        returns: the message.
        """
        return self.msg

def spaces(n: int) -> str:
    """Spaces.

    n: the count.
    returns: n spaces.
    """
    return "".join([" " for _ in range(n)])

def encode(s: str) -> str:
    """Render a string value as an output string.

    s: the value.
    returns: the quoted, escaped text.
    """
    var out = "\""
    for c in s:
        if c == '"':
            out += "\\\""
        elif c == '\\':
            out += "\\\\"
        elif int(c) == 8:
            out += "\\b"
        elif int(c) == 12:
            out += "\\f"
        elif int(c) == 10:
            out += "\\n"
        elif int(c) == 13:
            out += "\\r"
        elif int(c) == 9:
            out += "\\t"
        else:
            out += str(c)
    out += "\""
    return out

class Parser:
    """A recursive descent parser.

    cs: the document characters.
    i: the current index.
    """
    cs: list[char]
    i: int = 0

    def err(self, msg: str) -> PErr:
        """Build an error at the current position.

        msg: the message unless at the end.
        returns: the error.
        """
        if self.i >= len(self.cs):
            return PErr(len(self.cs), "unexpected end of input")
        return PErr(self.i, msg)

    def skip_ws(var self):
        """Skip whitespace."""
        while self.i < len(self.cs):
            c = self.cs[self.i]
            if c == ' ' or c == '\t' or c == '\n':
                self.i += 1
            else:
                break

    def string(var self) -> str throws PErr:
        """Parse a string starting at its opening quote.

        returns: its decoded value.
        throws PErr: invalid string.
        """
        self.i += 1
        var out = ""
        while true:
            if self.i >= len(self.cs):
                raise self.err("")
            c = self.cs[self.i]
            if c == '"':
                self.i += 1
                break
            if c == '\\':
                self.i += 1
                if self.i >= len(self.cs):
                    raise self.err("")
                e = self.cs[self.i]
                if e == '"' or e == '\\' or e == '/':
                    out += str(e)
                elif e == 'b':
                    out += str(char(8))
                elif e == 'f':
                    out += str(char(12))
                elif e == 'n':
                    out += str(char(10))
                elif e == 'r':
                    out += str(char(13))
                elif e == 't':
                    out += str(char(9))
                else:
                    raise self.err("invalid escape")
                self.i += 1
            elif int(c) < 32 or int(c) == 127:
                raise self.err("control character in string")
            else:
                out += str(c)
                self.i += 1
        return out

    def number(var self) -> str throws PErr:
        """Parse a number.

        returns: its text.
        throws PErr: invalid number.
        """
        start = self.i
        if self.cs[self.i] == '-':
            self.i += 1
            if self.i >= len(self.cs):
                raise self.err("")
            d = self.cs[self.i]
            if not (d >= '0' and d <= '9'):
                raise self.err("invalid number")
        if self.cs[self.i] == '0':
            self.i += 1
        else:
            while self.i < len(self.cs) and self.cs[self.i] >= '0' and self.cs[self.i] <= '9':
                self.i += 1
        if self.i < len(self.cs):
            c = self.cs[self.i]
            if c == '.' or c == 'e' or c == 'E' or (c >= '0' and c <= '9'):
                raise self.err("invalid number")
        return "".join([str(self.cs[j]) for j in range(start, self.i)])

    def literal(var self, word: str) -> str throws PErr:
        """Parse a keyword.

        word: the keyword.
        returns: the keyword.
        throws PErr: invalid literal.
        """
        for k in range(len(word)):
            if self.i >= len(self.cs):
                raise self.err("")
            if self.cs[self.i] != word[k]:
                raise self.err("invalid literal")
            self.i += 1
        return word

    def value(var self, depth: int) -> (str, bool) throws PErr:
        """Parse a value.

        depth: nesting depth.
        returns: rendered text and whether it is a simple scalar.
        throws PErr: invalid text.
        """
        if self.i >= len(self.cs):
            raise self.err("")
        c = self.cs[self.i]
        if c == '"':
            s = self.string()
            return (encode(s), true)
        if c == '-' or (c >= '0' and c <= '9'):
            n = self.number()
            return (n, true)
        if c == 't':
            w = self.literal("true")
            return (w, true)
        if c == 'f':
            w = self.literal("false")
            return (w, true)
        if c == 'n':
            w = self.literal("null")
            return (w, true)
        if c == '[':
            self.i += 1
            self.skip_ws()
            if self.i < len(self.cs) and self.cs[self.i] == ']':
                self.i += 1
                return ("[]", false)
            var items: list[str] = []
            var simple = true
            while true:
                self.skip_ws()
                r = self.value(depth + 1)
                items.append(r[0])
                if not r[1]:
                    simple = false
                self.skip_ws()
                if self.i >= len(self.cs):
                    raise self.err("")
                d = self.cs[self.i]
                if d == ',':
                    self.i += 1
                elif d == ']':
                    self.i += 1
                    break
                else:
                    raise self.err("expected ',' or ']'")
            if simple:
                body = ", ".join(items)
                return (f"[{body}]", false)
            ind = spaces(2 * (depth + 1))
            parts = [ind + x for x in items]
            body = ",\n".join(parts)
            return ("[\n" + body + "\n" + spaces(2 * depth) + "]", false)
        if c == '{':
            self.i += 1
            self.skip_ws()
            if self.i < len(self.cs) and self.cs[self.i] == '}':
                self.i += 1
                return ("{}", false)
            var members: dict[str, str] = {}
            while true:
                self.skip_ws()
                if self.i >= len(self.cs) or self.cs[self.i] != '"':
                    raise self.err("expected key")
                keystart = self.i
                k = self.string()
                if k in members:
                    raise PErr(keystart, "duplicate key " + encode(k))
                self.skip_ws()
                if self.i >= len(self.cs) or self.cs[self.i] != ':':
                    raise self.err("expected ':'")
                self.i += 1
                self.skip_ws()
                r = self.value(depth + 1)
                members.set(k, r[0])
                self.skip_ws()
                if self.i >= len(self.cs):
                    raise self.err("")
                d = self.cs[self.i]
                if d == ',':
                    self.i += 1
                elif d == '}':
                    self.i += 1
                    break
                else:
                    raise self.err("expected ',' or '}'")
            ind = spaces(2 * (depth + 1))
            var parts: list[str] = []
            for k in sorted(members.keys()):
                parts.append(ind + encode(k) + ": " + members[k])
            body = ",\n".join(parts)
            return ("{\n" + body + "\n" + spaces(2 * depth) + "}", false)
        raise self.err("expected value")

    def document(var self) -> str throws PErr:
        """Parse a whole document.

        returns: the rendered value.
        throws PErr: invalid document.
        """
        self.skip_ws()
        r = self.value(0)
        self.skip_ws()
        if self.i < len(self.cs):
            raise self.err("trailing content")
        return r[0]

def locate(cs: list[char], pos: int, start: int) -> str:
    """Line and column text of a position.

    cs: the document characters.
    pos: the index.
    start: the line number of the document's first line.
    returns: `line L, column C`.
    """
    var line = start
    var last = -1
    for j in range(pos):
        if cs[j] == '\n':
            line += 1
            last = j
    col = pos - last
    return f"line {line}, column {col}"

def run_doc(text: str, start: int, results: var list[str]) -> bool:
    """Process one document.

    text: its text.
    start: its first line number.
    results: output texts, appended to.
    returns: true when valid.
    """
    cs = list(text)
    var p = Parser(list(text))
    try:
        out = p.document()
        results.append(out)
        return true
    except PErr as e:
        where = locate(cs, e.pos, start)
        results.append(f"error at {where}: {e.msg}")
        return false
    return false

def main() throws IoError:
    """Read stdin and print each document's result.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    parts = text.split("\n")
    var lines: list[str] = []
    if len(text) > 0:
        for k in range(len(parts) - 1):
            lines.append(parts[k])
    var results: list[str] = []
    var allok = true
    var cur = ""
    var curstart = 1
    for idx, line in enumerate(lines, 1):
        if line == "---":
            if not run_doc(cur, curstart, results):
                allok = false
            cur = ""
            curstart = idx + 1
        else:
            cur += line + "\n"
    if not run_doc(cur, curstart, results):
        allok = false
    for k in range(len(results)):
        if k > 0:
            print("---")
        print(results[k])
    if not allok:
        exit(1)
```