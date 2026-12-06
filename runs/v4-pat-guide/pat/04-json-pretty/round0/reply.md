```pat
"""Validate and pretty-print documents in a strict JSON subset."""

class PErr:
    """A parse error.

    pos: index in the document where it is reported.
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

class Node:
    """A rendered value.

    lines: its lines, with indentation relative to its own start.
    simple: true for a string, number, true, false or null.
    """
    lines: list[str]
    simple: bool

class Parser:
    """A recursive descent parser.

    cs: the document characters.
    pos: the current index.
    """
    cs: list[char]
    pos: int

    def mk(self, msg: str) -> PErr:
        """Build an error at the current position.

        msg: the message unless at the end.
        returns: the error.
        """
        if self.pos >= len(self.cs):
            return PErr(self.pos, "unexpected end of input")
        return PErr(self.pos, msg)

    def skip_ws(var self):
        """Skip whitespace."""
        while self.pos < len(self.cs):
            c = self.cs[self.pos]
            if c == ' ' or c == '\t' or c == '\n':
                self.pos += 1
            else:
                break

    def parse_string(var self) -> str throws PErr:
        """Parse a string starting at its opening quote.

        returns: the decoded value.
        throws PErr: on a bad string.
        """
        self.pos += 1
        var out = ""
        while true:
            if self.pos >= len(self.cs):
                raise self.mk("control character in string")
            c = self.cs[self.pos]
            if c == '"':
                self.pos += 1
                return out
            if c == '\\':
                self.pos += 1
                if self.pos >= len(self.cs):
                    raise self.mk("invalid escape")
                e = self.cs[self.pos]
                var r = ' '
                if e == '"':
                    r = '"'
                elif e == '\\':
                    r = '\\'
                elif e == '/':
                    r = '/'
                elif e == 'b':
                    r = char(8)
                elif e == 'f':
                    r = char(12)
                elif e == 'n':
                    r = char(10)
                elif e == 'r':
                    r = char(13)
                elif e == 't':
                    r = char(9)
                else:
                    raise self.mk("invalid escape")
                out += r
                self.pos += 1
            elif int(c) < 32 or int(c) == 127:
                raise self.mk("control character in string")
            else:
                out += c
                self.pos += 1
        return out

    def parse_literal(var self, word: str) -> Node throws PErr:
        """Parse true, false or null.

        word: the expected word.
        returns: the node.
        throws PErr: on a wrong letter.
        """
        for w in word:
            if self.pos >= len(self.cs):
                raise self.mk("invalid literal")
            if self.cs[self.pos] != w:
                raise self.mk("invalid literal")
            self.pos += 1
        return Node([word], true)

    def is_digit(self, c: char) -> bool:
        """Test for a digit.

        c: the character.
        returns: true if 0-9.
        """
        return c >= '0' and c <= '9'

    def parse_number(var self) -> Node throws PErr:
        """Parse a number.

        returns: the node.
        throws PErr: on a bad number.
        """
        start = self.pos
        if self.cs[self.pos] == '-':
            self.pos += 1
            if self.pos >= len(self.cs):
                raise self.mk("invalid number")
            if not self.is_digit(self.cs[self.pos]):
                raise self.mk("invalid number")
        if self.cs[self.pos] == '0':
            self.pos += 1
        else:
            while self.pos < len(self.cs) and self.is_digit(self.cs[self.pos]):
                self.pos += 1
        if self.pos < len(self.cs):
            c = self.cs[self.pos]
            if c == '.' or c == 'e' or c == 'E' or self.is_digit(c):
                raise self.mk("invalid number")
        text = "".join([str(self.cs[i]) for i in range(start, self.pos)])
        return Node([text], true)

    def parse_array(var self) -> Node throws PErr:
        """Parse an array.

        returns: the node.
        throws PErr: on a syntax error.
        """
        self.pos += 1
        self.skip_ws()
        if self.pos < len(self.cs) and self.cs[self.pos] == ']':
            self.pos += 1
            return Node(["[]"], false)
        var items: list[Node] = []
        while true:
            self.skip_ws()
            node = self.parse_value()
            items.append(node)
            self.skip_ws()
            if self.pos >= len(self.cs):
                raise self.mk("")
            c = self.cs[self.pos]
            if c == ',':
                self.pos += 1
            elif c == ']':
                self.pos += 1
                break
            else:
                raise self.mk("expected ',' or ']'")
        var out: list[str] = []
        if all([n.simple for n in items]):
            heads = [n.lines[0] for n in items]
            sep = ", ".join(heads)
            out.append("[" + sep + "]")
            return Node(out, false)
        out.append("[")
        for k, n in enumerate(items):
            for j, l in enumerate(n.lines):
                var text = l
                if j == len(n.lines) - 1 and k < len(items) - 1:
                    text += ","
                out.append("  " + text)
        out.append("]")
        return Node(out, false)

    def parse_object(var self) -> Node throws PErr:
        """Parse an object.

        returns: the node.
        throws PErr: on a syntax error or duplicate key.
        """
        self.pos += 1
        self.skip_ws()
        if self.pos < len(self.cs) and self.cs[self.pos] == '}':
            self.pos += 1
            return Node(["{}"], false)
        var keys: list[str] = []
        var nodes: list[Node] = []
        var seen: set[str] = set()
        while true:
            self.skip_ws()
            if self.pos >= len(self.cs):
                raise self.mk("")
            if self.cs[self.pos] != '"':
                raise self.mk("expected key")
            start = self.pos
            key = self.parse_string()
            if key in seen:
                raise PErr(start, f"duplicate key {quote(key)}")
            seen.add(key)
            self.skip_ws()
            if self.pos >= len(self.cs):
                raise self.mk("")
            if self.cs[self.pos] != ':':
                raise self.mk("expected ':'")
            self.pos += 1
            self.skip_ws()
            node = self.parse_value()
            keys.append(key)
            nodes.append(node)
            self.skip_ws()
            if self.pos >= len(self.cs):
                raise self.mk("")
            c = self.cs[self.pos]
            if c == ',':
                self.pos += 1
            elif c == '}':
                self.pos += 1
                break
            else:
                raise self.mk("expected ',' or '}'")
        var pairs: list[(str, int)] = []
        for i in range(len(keys)):
            pairs.append((keys[i], i))
        pairs.sort()
        var out: list[str] = ["{"]
        for k, pr in enumerate(pairs):
            i = pr[1]
            n = nodes[i]
            for j, l in enumerate(n.lines):
                var text = l
                if j == 0:
                    text = quote(keys[i]) + ": " + l
                if j == len(n.lines) - 1 and k < len(pairs) - 1:
                    text += ","
                out.append("  " + text)
        out.append("}")
        return Node(out, false)

    def parse_value(var self) -> Node throws PErr:
        """Parse any value.

        returns: the node.
        throws PErr: on a syntax error.
        """
        if self.pos >= len(self.cs):
            raise self.mk("expected value")
        c = self.cs[self.pos]
        if c == '"':
            s = self.parse_string()
            return Node([quote(s)], true)
        if c == '{':
            return self.parse_object()
        if c == '[':
            return self.parse_array()
        if c == 't':
            return self.parse_literal("true")
        if c == 'f':
            return self.parse_literal("false")
        if c == 'n':
            return self.parse_literal("null")
        if c == '-' or self.is_digit(c):
            return self.parse_number()
        raise self.mk("expected value")

    def parse_doc(var self) -> Node throws PErr:
        """Parse a whole document.

        returns: the node.
        throws PErr: on a syntax error.
        """
        self.skip_ws()
        node = self.parse_value()
        self.skip_ws()
        if self.pos < len(self.cs):
            raise self.mk("trailing content")
        return node

def quote(s: str) -> str:
    """Print a string value as an output string.

    s: the value.
    returns: the quoted text.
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
            out += c
    out += "\""
    return out

def process(cs: list[char], start: int) -> list[str]:
    """Process one document.

    cs: its characters.
    start: its first line number.
    returns: the output lines.
    """
    var p = Parser(cs.clone(), 0)
    var result: list[str] = []
    try:
        node = p.parse_doc()
        result = node.lines.clone()
    except PErr as e:
        var line = start
        var ls = 0
        for i in range(e.pos):
            if cs[i] == '\n':
                line += 1
                ls = i + 1
        col = e.pos - ls + 1
        result = [f"error at line {line}, column {col}: {e.msg}"]
    return result

def main() throws IoError:
    """Read stdin, validate each document and print the results.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var cur: list[char] = []
    var curstart = 1
    var docs: list[list[str]] = []
    var bad = false
    for i, line in enumerate(lines, 1):
        if line == "---":
            r = process(cur, curstart)
            if r[0].starts_with("error at line"):
                bad = true
            docs.append(r)
            cur.clear()
            curstart = i + 1
        else:
            cur.extend(list(line))
            cur.append('\n')
    r2 = process(cur, curstart)
    if r2[0].starts_with("error at line"):
        bad = true
    docs.append(r2)
    for k, d in enumerate(docs):
        if k > 0:
            print("---")
        for l in d:
            print(l)
    if bad:
        exit(1)
```