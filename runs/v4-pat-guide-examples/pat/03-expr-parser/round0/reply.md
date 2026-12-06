```pat
"""Parse and evaluate integer expressions, one per line, with error columns."""

class ParseError:
    """A parse error.

    text: the full message.
    """
    text: str

    @trait(Error)
    def message(self) -> str:
        """The report.

        returns: the message.
        """
        return self.text

class EvalError:
    """An evaluation error.

    text: the message.
    """
    text: str

    @trait(Error)
    def message(self) -> str:
        """The report.

        returns: the message.
        """
        return self.text

class Parser:
    """Token list, cursor and syntax tree arrays.

    tkind: token kinds (0 int, 1 name, 2 operator, 3 bad char).
    ttext: token texts.
    tcol: token start columns.
    endcol: column for end of input.
    pos: the cursor.
    nkind: node kinds (0 int, 1 name, 2 neg, 3 binary).
    na: left child.
    nb: right child.
    nval: integer value.
    nstr: name or operator.
    target: assigned variable or empty.
    """
    tkind: list[int]
    ttext: list[str]
    tcol: list[int]
    endcol: int
    pos: int
    nkind: list[int]
    na: list[int]
    nb: list[int]
    nval: list[int]
    nstr: list[str]
    target: str

    def at_op(self, s: str) -> bool:
        """Whether the current token is the operator s.

        s: the operator.
        returns: true if it matches.
        """
        return self.pos < len(self.tkind) and self.tkind[self.pos] == 2 and self.ttext[self.pos] == s

    def fail(self) throws ParseError:
        """Raise the parse error for the current position.

        throws ParseError: always.
        """
        if self.pos >= len(self.tkind):
            raise ParseError(f"error at column {self.endcol}: unexpected end of input")
        col = self.tcol[self.pos]
        t = self.ttext[self.pos]
        if self.tkind[self.pos] == 3:
            raise ParseError(f"error at column {col}: unexpected character '{t}'")
        raise ParseError(f"error at column {col}: unexpected token '{t}'")

    def add(var self, kind: int, a: int, b: int, v: int, s: str) -> int:
        """Add a node.

        kind: node kind.
        a: left child.
        b: right child.
        v: value.
        s: name or operator.
        returns: the node id.
        """
        self.nkind.append(kind)
        self.na.append(a)
        self.nb.append(b)
        self.nval.append(v)
        self.nstr.append(s)
        return len(self.nkind) - 1

    def expr(var self) -> int throws ParseError:
        """Parse an expr.

        returns: node id.
        throws ParseError: invalid syntax.
        """
        var left = self.term()
        while self.at_op("+") or self.at_op("-"):
            op = self.ttext[self.pos]
            self.pos += 1
            right = self.term()
            left = self.add(3, left, right, 0, op)
        return left

    def term(var self) -> int throws ParseError:
        """Parse a term.

        returns: node id.
        throws ParseError: invalid syntax.
        """
        var left = self.factor()
        while self.at_op("*") or self.at_op("/") or self.at_op("%"):
            op = self.ttext[self.pos]
            self.pos += 1
            right = self.factor()
            left = self.add(3, left, right, 0, op)
        return left

    def factor(var self) -> int throws ParseError:
        """Parse a factor.

        returns: node id.
        throws ParseError: invalid syntax.
        """
        if self.at_op("-"):
            self.pos += 1
            x = self.factor()
            return self.add(2, x, -1, 0, "")
        return self.power()

    def power(var self) -> int throws ParseError:
        """Parse a power.

        returns: node id.
        throws ParseError: invalid syntax.
        """
        a = self.atom()
        if self.at_op("^"):
            self.pos += 1
            b = self.factor()
            return self.add(3, a, b, 0, "^")
        return a

    def atom(var self) -> int throws ParseError:
        """Parse an atom.

        returns: node id.
        throws ParseError: invalid syntax.
        """
        if self.pos >= len(self.tkind):
            self.fail()
            return -1
        k = self.tkind[self.pos]
        t = self.ttext[self.pos]
        if k == 0:
            n = t.parse_int().unwrap()
            self.pos += 1
            return self.add(0, -1, -1, n, "")
        if k == 1:
            self.pos += 1
            return self.add(1, -1, -1, 0, t)
        if self.at_op("("):
            self.pos += 1
            e = self.expr()
            if not self.at_op(")"):
                self.fail()
                return -1
            self.pos += 1
            return e
        self.fail()
        return -1

def tokenize(line: str) -> Parser:
    """Split a line into tokens.

    line: the text.
    returns: a parser holding the tokens.
    """
    chars = list(line)
    n = len(chars)
    var tk: list[int] = []
    var tt: list[str] = []
    var tc: list[int] = []
    var i = 0
    while i < n:
        c = chars[i]
        if c == ' ':
            i += 1
            continue
        var t = ""
        var kind = 3
        start = i
        if c >= '0' and c <= '9':
            kind = 0
            while i < n and chars[i] >= '0' and chars[i] <= '9':
                t += str(chars[i])
                i += 1
        elif (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_':
            kind = 1
            while i < n and ((chars[i] >= 'a' and chars[i] <= 'z') or (chars[i] >= 'A' and chars[i] <= 'Z') or chars[i] == '_' or (chars[i] >= '0' and chars[i] <= '9')):
                t += str(chars[i])
                i += 1
        else:
            if "+-*/%^()=".contains(str(c)):
                kind = 2
            t = str(c)
            i += 1
        tk.append(kind)
        tt.append(t)
        tc.append(start + 1)
    return Parser(move tk, move tt, move tc, n + 1, 0, [], [], [], [], [], "")

def parse_line(p: var Parser) -> int throws ParseError:
    """Parse a whole line.

    p: the parser.
    returns: the root node id.
    throws ParseError: invalid syntax.
    """
    if len(p.tkind) >= 2 and p.tkind[0] == 1 and p.tkind[1] == 2 and p.ttext[1] == "=":
        p.target = p.ttext[0]
        p.pos = 2
    root = p.expr()
    if p.pos < len(p.tkind):
        p.fail()
    return root

def evaluate(p: Parser, id: int, vars: dict[str, int]) -> int throws EvalError:
    """Evaluate a node.

    p: the parser with the tree.
    id: the node.
    vars: the variables.
    returns: the value.
    throws EvalError: an evaluation error.
    """
    k = p.nkind[id]
    if k == 0:
        return p.nval[id]
    if k == 1:
        name = p.nstr[id]
        match vars.get(name):
            case Some(v):
                return v
            case None:
                raise EvalError(f"undefined variable {name}")
    if k == 2:
        v = evaluate(p, p.na[id], vars)
        return -v
    l = evaluate(p, p.na[id], vars)
    r = evaluate(p, p.nb[id], vars)
    op = p.nstr[id]
    if op == "+":
        return l + r
    if op == "-":
        return l - r
    if op == "*":
        return l * r
    if op == "/" or op == "%":
        if r == 0:
            raise EvalError("division by zero")
        if op == "/":
            return l / r
        return l - r * (l / r)
    if r < 0:
        raise EvalError("negative exponent")
    var res = 1
    for _ in range(r):
        res *= l
    return res

def render(p: Parser, id: int) -> str:
    """Fully parenthesized form of a node.

    p: the parser with the tree.
    id: the node.
    returns: the form.
    """
    k = p.nkind[id]
    if k == 0:
        v = p.nval[id]
        return f"{v}"
    if k == 1:
        return p.nstr[id]
    if k == 2:
        x = render(p, p.na[id])
        return f"(-{x})"
    l = render(p, p.na[id])
    r = render(p, p.nb[id])
    op = p.nstr[id]
    return f"({l} {op} {r})"

def main() throws IoError:
    """Process every line on stdin.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var vars: dict[str, int] = {}
    var bad = 0
    for line in lines:
        if line.replace(" ", "") == "":
            continue
        var p = tokenize(line)
        try:
            root = parse_line(p)
            v = evaluate(p, root, vars)
            form = render(p, root)
            if p.target != "":
                print(f"{p.target} := {form} = {v}")
                vars.set(p.target, v)
            else:
                print(f"{form} = {v}")
        except ParseError as e:
            print(e.message())
            bad += 1
        except EvalError as e:
            print(f"error: {e.message()}")
            bad += 1
    if bad > 0:
        exit(1)
```