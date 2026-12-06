"""JSON subset validator and pretty-printer."""

def enc(s: str) -> str:
    """Encode a string value as an output string.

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

class P:
    """Parser state and node arena.

    text: the document characters.
    pos: current offset.
    err_pos: error offset or -1.
    err_msg: error message.
    kind: node kinds (0 literal, 1 string, 2 array, 3 object).
    txt: node texts.
    kids: node children.
    keys: node member keys.
    """
    text: list[char]
    pos: int
    err_pos: int
    err_msg: str
    kind: list[int]
    txt: list[str]
    kids: list[list[int]]
    keys: list[list[str]]

    def fail(var self, msg: str):
        """Record an error at the current position.

        msg: the message.
        """
        self.err_pos = self.pos
        if self.pos >= len(self.text):
            self.err_msg = "unexpected end of input"
        else:
            self.err_msg = msg

    def ws(var self):
        """Skip whitespace."""
        while self.pos < len(self.text):
            c = self.text[self.pos]
            if c == ' ' or c == '\t' or c == '\n':
                self.pos += 1
            else:
                break

    def node(var self, k: int, t: str) -> int:
        """Allocate a node.

        k: kind.
        t: text.
        returns: its id.
        """
        self.kind.append(k)
        self.txt.append(t)
        var a: list[int] = []
        self.kids.append(move a)
        var b: list[str] = []
        self.keys.append(move b)
        return len(self.kind) - 1

    def string(var self) -> str:
        """Parse a string at the opening quote.

        returns: its value (meaningless on error).
        """
        self.pos += 1
        var out = ""
        while true:
            if self.pos >= len(self.text):
                self.fail("")
                return out
            c = self.text[self.pos]
            if c == '"':
                self.pos += 1
                return out
            if int(c) < 32 or int(c) == 127:
                self.fail("control character in string")
                return out
            if c == '\\':
                self.pos += 1
                if self.pos >= len(self.text):
                    self.fail("")
                    return out
                e = self.text[self.pos]
                if e == '"':
                    out += "\""
                elif e == '\\':
                    out += "\\"
                elif e == '/':
                    out += "/"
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
                    self.fail("invalid escape")
                    return out
                self.pos += 1
            else:
                out += str(c)
                self.pos += 1
        return out

    def literal(var self, word: str, depth: int) -> int:
        """Parse a keyword.

        word: the keyword.
        depth: unused.
        returns: node id or -1.
        """
        for w in word:
            if self.pos >= len(self.text):
                self.fail("")
                return -1
            if self.text[self.pos] != w:
                self.fail("invalid literal")
                return -1
            self.pos += 1
        return self.node(0, word)

    def number(var self) -> int:
        """Parse a number.

        returns: node id or -1.
        """
        start = self.pos
        if self.text[self.pos] == '-':
            self.pos += 1
            if self.pos >= len(self.text) or not (self.text[self.pos] >= '0' and self.text[self.pos] <= '9'):
                self.fail("invalid number")
                return -1
        if self.text[self.pos] == '0':
            self.pos += 1
        else:
            while self.pos < len(self.text) and self.text[self.pos] >= '0' and self.text[self.pos] <= '9':
                self.pos += 1
        if self.pos < len(self.text):
            c = self.text[self.pos]
            if c == '.' or c == 'e' or c == 'E' or (c >= '0' and c <= '9'):
                self.fail("invalid number")
                return -1
        return self.node(0, "".join([str(x) for x in self.text[start:self.pos]]))

    def value(var self) -> int:
        """Parse a value.

        returns: node id or -1.
        """
        if self.pos >= len(self.text):
            self.fail("expected value")
            return -1
        c = self.text[self.pos]
        if c == '{':
            return self.object()
        if c == '[':
            return self.array()
        if c == '"':
            s = self.string()
            if self.err_pos >= 0:
                return -1
            return self.node(1, s)
        if c == '-' or (c >= '0' and c <= '9'):
            return self.number()
        if c == 't':
            return self.literal("true", 0)
        if c == 'f':
            return self.literal("false", 0)
        if c == 'n':
            return self.literal("null", 0)
        self.fail("expected value")
        return -1

    def array(var self) -> int:
        """Parse an array.

        returns: node id or -1.
        """
        id = self.node(2, "")
        self.pos += 1
        self.ws()
        if self.pos < len(self.text) and self.text[self.pos] == ']':
            self.pos += 1
            return id
        while true:
            self.ws()
            v = self.value()
            if v < 0:
                return -1
            self.kids[id].append(v)
            self.ws()
            if self.pos < len(self.text) and self.text[self.pos] == ',':
                self.pos += 1
            elif self.pos < len(self.text) and self.text[self.pos] == ']':
                self.pos += 1
                return id
            else:
                self.fail("expected ',' or ']'")
                return -1
        return id

    def object(var self) -> int:
        """Parse an object.

        returns: node id or -1.
        """
        id = self.node(3, "")
        self.pos += 1
        self.ws()
        if self.pos < len(self.text) and self.text[self.pos] == '}':
            self.pos += 1
            return id
        var members: list[(str, int)] = []
        var seen: set[str] = set()
        while true:
            self.ws()
            if self.pos >= len(self.text) or self.text[self.pos] != '"':
                self.fail("expected key")
                return -1
            kstart = self.pos
            k = self.string()
            if self.err_pos >= 0:
                return -1
            if k in seen:
                self.err_pos = kstart
                self.err_msg = "duplicate key " + enc(k)
                return -1
            seen.add(k)
            self.ws()
            if self.pos >= len(self.text) or self.text[self.pos] != ':':
                self.fail("expected ':'")
                return -1
            self.pos += 1
            self.ws()
            v = self.value()
            if v < 0:
                return -1
            members.append((k, v))
            self.ws()
            if self.pos < len(self.text) and self.text[self.pos] == ',':
                self.pos += 1
            elif self.pos < len(self.text) and self.text[self.pos] == '}':
                self.pos += 1
                break
            else:
                self.fail("expected ',' or '}'")
                return -1
        for m in sorted(members):
            self.keys[id].append(m[0])
            self.kids[id].append(m[1])
        return id

    def render(self, id: int, indent: int) -> str:
        """Pretty-print a node.

        id: the node.
        indent: indentation of the line holding its start.
        returns: the text, first line unindented.
        """
        k = self.kind[id]
        if k == 0:
            return self.txt[id]
        if k == 1:
            return enc(self.txt[id])
        n = len(self.kids[id])
        op = "[" if k == 2 else "{"
        cl = "]" if k == 2 else "}"
        if n == 0:
            return op + cl
        var simple = k == 2
        for c in self.kids[id]:
            if self.kind[c] >= 2:
                simple = false
        if simple:
            parts = [self.render(c, 0) for c in self.kids[id]]
            return op + ", ".join(parts) + cl
        pad = format("", f"<{indent + 2}")
        var out = op + "\n"
        for i in range(n):
            c = self.kids[id][i]
            out += pad
            if k == 3:
                out += enc(self.keys[id][i]) + ": "
            out += self.render(c, indent + 2)
            if i < n - 1:
                out += ","
            out += "\n"
        out += format("", f"<{indent}") + cl
        return out

def check(text: list[char], first: int) -> (str, bool):
    """Process one document.

    text: its characters.
    first: line number of its first line.
    returns: the output and whether it is valid.
    """
    var p = P(text.clone(), 0, -1, "", [], [], [], [])
    p.ws()
    var id = p.value()
    if id >= 0:
        p.ws()
        if p.pos < len(p.text):
            p.fail("trailing content")
            id = -1
    if id >= 0:
        return (p.render(id, 0), true)
    var line = first
    var last = -1
    for i in range(p.err_pos):
        if text[i] == '\n':
            line += 1
            last = i
    col = p.err_pos - last
    return (f"error at line {line}, column {col}: {p.err_msg}", false)

def main() throws IoError:
    """Read stdin and process each document.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var docs: list[list[char]] = []
    var firsts: list[int] = []
    var cur: list[char] = []
    var start = 1
    for i, line in enumerate(lines, 1):
        if line == "---":
            docs.append(move cur)
            firsts.append(start)
            cur = []
            start = i + 1
        else:
            cur.extend(list(line))
            cur.append('\n')
    docs.append(move cur)
    firsts.append(start)
    var bad = false
    for i in range(len(docs)):
        r = check(docs[i], firsts[i])
        if i > 0:
            print("---")
        print(r[0])
        if not r[1]:
            bad = true
    if bad:
        exit(1)
