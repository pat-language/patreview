The compiler rejected `self.fail(self.pos, ...)`: reading `self.pos` in the argument list conflicts with the mutable borrow of `self` for the call. I added a `fail_here` method that reads the position itself, and every `fail(self.pos, ...)` call now uses it. The rest of the program is unchanged, and I haven't recompiled it.

```pat
"""JSON subset validator and pretty-printer."""

from std.fs import read_file


class Parser:
    """Parser state for one document.

    cs: the character codes of the document.
    s: the document text.
    pos: the current position.
    err: whether an error was found.
    epos: the position of the error.
    emsg: the message of the error.
    scalar: whether the last value parsed was a scalar.
    """
    cs: list[int]
    s: str
    pos: int
    err: bool
    epos: int
    emsg: str
    scalar: bool

    def fail_here(var self, msg: str):
        """Record a syntax error at the current position.

        msg: the message, unless the position is the end of the document.
        """
        if self.err:
            return
        self.err = true
        self.epos = self.pos
        if self.pos >= len(self.cs):
            self.emsg = "unexpected end of input"
        else:
            self.emsg = msg

    def fail_raw(var self, p: int, msg: str):
        """Record an error with its message as given.

        p: the position.
        msg: the message.
        """
        if self.err:
            return
        self.err = true
        self.epos = p
        self.emsg = msg

    def skip_ws(var self):
        """Skip whitespace."""
        var n = len(self.cs)
        while self.pos < n:
            var c = self.cs[self.pos]
            if c == 32 or c == 9 or c == 10:
                self.pos += 1
            else:
                return

    def parse_string(var self) -> str:
        """Parse a string starting at its opening quote.

        returns: the decoded value.
        """
        var parts: list[str] = []
        var n = len(self.cs)
        self.pos += 1
        while true:
            if self.pos >= n:
                self.fail_here("")
                return ""
            var c = self.cs[self.pos]
            if c == 34:
                self.pos += 1
                break
            if c == 92:
                self.pos += 1
                if self.pos >= n:
                    self.fail_here("")
                    return ""
                var e = self.cs[self.pos]
                var d = match e:
                    case 34: 34
                    case 92: 92
                    case 47: 47
                    case 98: 8
                    case 102: 12
                    case 110: 10
                    case 114: 13
                    case 116: 9
                    case _: -1
                if d < 0:
                    self.fail_here("invalid escape")
                    return ""
                parts.append(str(char(d)))
                self.pos += 1
            elif c < 32 or c == 127:
                self.fail_here("control character in string")
                return ""
            else:
                parts.append(str(char(c)))
                self.pos += 1
        return "".join(parts)

    def parse_number(var self) -> str:
        """Parse a number.

        returns: its text.
        """
        var n = len(self.cs)
        var start = self.pos
        if self.cs[self.pos] == 45:
            self.pos += 1
            if self.pos >= n or self.cs[self.pos] < 48 or self.cs[self.pos] > 57:
                self.fail_here("invalid number")
                return ""
        if self.cs[self.pos] == 48:
            self.pos += 1
        else:
            while self.pos < n and self.cs[self.pos] >= 48 and self.cs[self.pos] <= 57:
                self.pos += 1
        if self.pos < n:
            var c = self.cs[self.pos]
            if c == 46 or c == 101 or c == 69 or (c >= 48 and c <= 57):
                self.fail_here("invalid number")
                return ""
        self.scalar = true
        return self.s.byte_slice(start, self.pos)

    def parse_literal(var self, word: str) -> str:
        """Parse a literal word.

        word: true, false or null.
        returns: the word.
        """
        var n = len(self.cs)
        for k in range(word.byte_len()):
            if self.pos >= n:
                self.fail_here("")
                return ""
            if self.cs[self.pos] != int(word.byte(k)):
                self.fail_here("invalid literal")
                return ""
            self.pos += 1
        self.scalar = true
        return word

    def parse_value(var self, indent: int) -> str:
        """Parse a value and render it.

        indent: the indentation of the line holding the value's start.
        returns: the rendered value.
        """
        var n = len(self.cs)
        if self.pos >= n:
            self.fail_here("expected value")
            return ""
        var c = self.cs[self.pos]
        if c == 123:
            return self.parse_object(indent)
        if c == 91:
            return self.parse_array(indent)
        if c == 34:
            var v = self.parse_string()
            if self.err:
                return ""
            self.scalar = true
            return render_string(v)
        if c == 45 or (c >= 48 and c <= 57):
            return self.parse_number()
        if c == 116:
            return self.parse_literal("true")
        if c == 102:
            return self.parse_literal("false")
        if c == 110:
            return self.parse_literal("null")
        self.fail_here("expected value")
        return ""

    def parse_array(var self, indent: int) -> str:
        """Parse an array and render it.

        indent: the indentation of the line holding the array.
        returns: the rendered array.
        """
        var n = len(self.cs)
        self.pos += 1
        self.skip_ws()
        if self.pos < n and self.cs[self.pos] == 93:
            self.pos += 1
            self.scalar = false
            return "[]"
        var parts: list[str] = []
        var all_scalar = true
        while true:
            self.skip_ws()
            var v = self.parse_value(indent + 2)
            if self.err:
                return ""
            parts.append(v)
            if not self.scalar:
                all_scalar = false
            self.skip_ws()
            if self.pos >= n:
                self.fail_here("")
                return ""
            var c = self.cs[self.pos]
            if c == 44:
                self.pos += 1
            elif c == 93:
                self.pos += 1
                break
            else:
                self.fail_here("expected ',' or ']'")
                return ""
        self.scalar = false
        if all_scalar:
            return "[" + ", ".join(parts) + "]"
        var out = "[\n"
        for i in range(len(parts)):
            out = out + spaces(indent + 2) + parts[i]
            if i < len(parts) - 1:
                out = out + ","
            out = out + "\n"
        return out + spaces(indent) + "]"

    def parse_object(var self, indent: int) -> str:
        """Parse an object and render it.

        indent: the indentation of the line holding the object.
        returns: the rendered object.
        """
        var n = len(self.cs)
        self.pos += 1
        self.skip_ws()
        if self.pos < n and self.cs[self.pos] == 125:
            self.pos += 1
            self.scalar = false
            return "{}"
        var members: list[tuple[str, str]] = []
        var seen: set[str] = set()
        while true:
            self.skip_ws()
            if self.pos >= n or self.cs[self.pos] != 34:
                self.fail_here("expected key")
                return ""
            var keystart = self.pos
            var k = self.parse_string()
            if self.err:
                return ""
            if seen.contains(k):
                self.fail_raw(keystart, "duplicate key " + render_string(k))
                return ""
            seen.add(k)
            self.skip_ws()
            if self.pos >= n or self.cs[self.pos] != 58:
                self.fail_here("expected ':'")
                return ""
            self.pos += 1
            self.skip_ws()
            var v = self.parse_value(indent + 2)
            if self.err:
                return ""
            members.append((k, v))
            self.skip_ws()
            if self.pos >= n:
                self.fail_here("")
                return ""
            var c = self.cs[self.pos]
            if c == 44:
                self.pos += 1
            elif c == 125:
                self.pos += 1
                break
            else:
                self.fail_here("expected ',' or '}'")
                return ""
        members.sort()
        self.scalar = false
        var out = "{\n"
        var i = 0
        for k, v in members:
            out = out + spaces(indent + 2) + render_string(k) + ": " + v
            if i < len(members) - 1:
                out = out + ","
            out = out + "\n"
            i += 1
        return out + spaces(indent) + "}"


def spaces(n: int) -> str:
    """A run of spaces.

    n: how many.
    returns: the spaces.
    """
    var out = ""
    for i in range(n):
        out = out + " "
    return out


def render_string(v: str) -> str:
    """Print a string value as an output string.

    v: the value.
    returns: the quoted, escaped text.
    """
    var parts: list[str] = []
    for i in range(v.byte_len()):
        var b = int(v.byte(i))
        var t = match b:
            case 34: "\\\""
            case 92: "\\\\"
            case 8: "\\b"
            case 12: "\\f"
            case 10: "\\n"
            case 13: "\\r"
            case 9: "\\t"
            case _: str(char(b))
        parts.append(t)
    return "\"" + "".join(parts) + "\""


def process_doc(doc: str, start: int) -> tuple[str, bool]:
    """Check and render one document.

    doc: the document text.
    start: the line number of its first line.
    returns: the output text and whether the document is valid.
    """
    var cs: list[int] = []
    for i in range(doc.byte_len()):
        cs.append(int(doc.byte(i)))
    var p = Parser(move cs, doc, 0, false, 0, "", false)
    p.skip_ws()
    var out = p.parse_value(0)
    if not p.err:
        p.skip_ws()
        if p.pos < len(p.cs):
            p.fail_here("trailing content")
    if p.err:
        var line = start
        var linestart = 0
        for i in range(p.epos):
            if p.cs[i] == 10:
                line += 1
                linestart = i + 1
        var col = p.epos - linestart + 1
        return (f"error at line {line}, column {col}: {p.emsg}", false)
    return (out, true)


def main() -> int:
    """Read documents from stdin and print each pretty-printed or its error.

    returns: 1 if any document is invalid, else 0.
    """
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines: list[str] = []
    if len(text) > 0:
        lines = text.split("\n")
        lines.pop()
    var docs: list[str] = []
    var starts: list[int] = []
    var cur = ""
    var start = 1
    for i in range(len(lines)):
        if lines[i] == "---":
            docs.append(cur)
            starts.append(start)
            cur = ""
            start = i + 2
        else:
            cur = cur + lines[i] + "\n"
    docs.append(cur)
    starts.append(start)
    var bad = false
    for i in range(len(docs)):
        if i > 0:
            print("---")
        var res = process_doc(docs[i], starts[i])
        print(res[0])
        if not res[1]:
            bad = true
    if bad:
        return 1
    return 0
```