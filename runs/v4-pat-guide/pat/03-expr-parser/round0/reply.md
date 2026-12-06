```pat
"""Expression parser with error columns: parse, print the form, evaluate."""

class Ctx:
    """Parser state for one line.

    kinds: token kinds (0 int, 1 name, 2 operator, 3 bad char, 4 end).
    texts: token texts.
    cols: token start columns.
    pos: current token index.
    nk: node kinds (0 int, 1 name, 2 neg, 3 binary).
    na: left child of each node.
    nb: right child of each node.
    ns: node text (number, name or operator).
    nv: node integer value.
    target: assigned variable name, or empty.
    """
    kinds: list[int]
    texts: list[str]
    cols: list[int]
    pos: int
    nk: list[int]
    na: list[int]
    nb: list[int]
    ns: list[str]
    nv: list[int]
    target: str

    def is_op(self, s: str) -> bool:
        """Test whether the current token is a given operator.

        s: the operator text.
        returns: true if it matches.
        """
        return self.kinds[self.pos] == 2 and self.texts[self.pos] == s

    def fail(self) throws ValueError:
        """Raise the parse error for the current token.

        throws ValueError: always.
        """
        k = self.kinds[self.pos]
        col = self.cols[self.pos]
        t = self.texts[self.pos]
        if k == 4:
            raise ValueError(f"error at column {col}: unexpected end of input")
        if k == 3:
            raise ValueError(f"error at column {col}: unexpected character '{t}'")
        raise ValueError(f"error at column {col}: unexpected token '{t}'")

    def add_node(var self, k: int, a: int, b: int, s: str, v: int) -> int:
        """Append a node.

        k: kind.
        a: left child.
        b: right child.
        s: text.
        v: value.
        returns: the node index.
        """
        self.nk.append(k)
        self.na.append(a)
        self.nb.append(b)
        self.ns.append(s)
        self.nv.append(v)
        return len(self.nk) - 1

    def parse_expr(var self) -> int throws ValueError:
        """Parse expr.

        returns: node index.
        throws ValueError: parse error.
        """
        var l = self.parse_term()
        while self.is_op("+") or self.is_op("-"):
            op = self.texts[self.pos]
            self.pos += 1
            r = self.parse_term()
            l = self.add_node(3, l, r, op, 0)
        return l

    def parse_term(var self) -> int throws ValueError:
        """Parse term.

        returns: node index.
        throws ValueError: parse error.
        """
        var l = self.parse_factor()
        while self.is_op("*") or self.is_op("/") or self.is_op("%"):
            op = self.texts[self.pos]
            self.pos += 1
            r = self.parse_factor()
            l = self.add_node(3, l, r, op, 0)
        return l

    def parse_factor(var self) -> int throws ValueError:
        """Parse factor.

        returns: node index.
        throws ValueError: parse error.
        """
        if self.is_op("-"):
            self.pos += 1
            x = self.parse_factor()
            return self.add_node(2, x, 0, "-", 0)
        return self.parse_power()

    def parse_power(var self) -> int throws ValueError:
        """Parse power.

        returns: node index.
        throws ValueError: parse error.
        """
        a = self.parse_atom()
        if self.is_op("^"):
            self.pos += 1
            b = self.parse_factor()
            return self.add_node(3, a, b, "^", 0)
        return a

    def parse_atom(var self) -> int throws ValueError:
        """Parse atom.

        returns: node index.
        throws ValueError: parse error.
        """
        k = self.kinds[self.pos]
        if k == 0:
            v = self.texts[self.pos].parse_int().unwrap()
            self.pos += 1
            return self.add_node(0, 0, 0, str(v), v)
        if k == 1:
            name = self.texts[self.pos]
            self.pos += 1
            return self.add_node(1, 0, 0, name, 0)
        if self.is_op("("):
            self.pos += 1
            e = self.parse_expr()
            if self.is_op(")"):
                self.pos += 1
                return e
            self.fail()
            return 0
        self.fail()
        return 0

    def parse_line(var self) -> int throws ValueError:
        """Parse a whole line.

        returns: root node index.
        throws ValueError: parse error.
        """
        if len(self.kinds) >= 2 and self.kinds[0] == 1 and self.is_assign():
            self.target = self.texts[0]
            self.pos = 2
        r = self.parse_expr()
        if self.kinds[self.pos] != 4:
            self.fail()
        return r

    def is_assign(self) -> bool:
        """Test whether the second token is an equals sign.

        returns: true for an assignment.
        """
        return self.kinds[1] == 2 and self.texts[1] == "="

def make_ctx() -> Ctx:
    """Build an empty parser state.

    returns: the state.
    """
    var ks: list[int] = []
    var ts: list[str] = []
    var cs: list[int] = []
    var nk: list[int] = []
    var na: list[int] = []
    var nb: list[int] = []
    var ns: list[str] = []
    var nv: list[int] = []
    return Ctx(move ks, move ts, move cs, 0, move nk, move na, move nb, move ns, move nv, "")

def is_letter(ch: char) -> bool:
    """Letter or underscore test.

    ch: the character.
    returns: true if a name start.
    """
    return (ch >= 'a' and ch <= 'z') or (ch >= 'A' and ch <= 'Z') or ch == '_'

def is_digit(ch: char) -> bool:
    """Digit test.

    ch: the character.
    returns: true for 0-9.
    """
    return ch >= '0' and ch <= '9'

def add_tok(c: var Ctx, k: int, t: str, col: int):
    """Append a token.

    c: the state.
    k: kind.
    t: text.
    col: column.
    """
    c.kinds.append(k)
    c.texts.append(t)
    c.cols.append(col)

def tokenize(line: str, c: var Ctx):
    """Split a line into tokens, ending with a bad char or the end token.

    line: the text.
    c: the state to fill.
    """
    chars = list(line)
    n = len(chars)
    var i = 0
    var stopped = false
    while i < n:
        ch = chars[i]
        if ch == ' ':
            i += 1
        elif is_digit(ch):
            var s = ""
            start = i
            while i < n and is_digit(chars[i]):
                s += chars[i]
                i += 1
            add_tok(c, 0, s, start + 1)
        elif is_letter(ch):
            var s = ""
            start = i
            while i < n and (is_letter(chars[i]) or is_digit(chars[i])):
                s += chars[i]
                i += 1
            add_tok(c, 1, s, start + 1)
        elif ch == '+' or ch == '-' or ch == '*' or ch == '/' or ch == '%' or ch == '^' or ch == '(' or ch == ')' or ch == '=':
            add_tok(c, 2, str(ch), i + 1)
            i += 1
        else:
            add_tok(c, 3, str(ch), i + 1)
            stopped = true
            i = n
    add_tok(c, 4, "", n + 1)

def form(c: Ctx, i: int) -> str:
    """Fully parenthesized form of a node.

    c: the state.
    i: node index.
    returns: the form.
    """
    k = c.nk[i]
    if k == 2:
        x = form(c, c.na[i])
        return f"(-{x})"
    if k == 3:
        l = form(c, c.na[i])
        r = form(c, c.nb[i])
        op = c.ns[i]
        return f"({l} {op} {r})"
    return c.ns[i]

def evaluate(c: Ctx, i: int, vars: dict[str, int]) -> int throws ValueError:
    """Evaluate a node.

    c: the state.
    i: node index.
    vars: variable values.
    returns: the value.
    throws ValueError: evaluation error.
    """
    k = c.nk[i]
    if k == 0:
        return c.nv[i]
    if k == 1:
        name = c.ns[i]
        match vars.get(name):
            case Some(v):
                return v
            case None:
                raise ValueError(f"undefined variable {name}")
        return 0
    if k == 2:
        x = evaluate(c, c.na[i], vars)
        return -x
    a = evaluate(c, c.na[i], vars)
    b = evaluate(c, c.nb[i], vars)
    op = c.ns[i]
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/" or op == "%":
        if b == 0:
            raise ValueError("division by zero")
        if op == "/":
            return a / b
        return a % b
    if b < 0:
        raise ValueError("negative exponent")
    var r = 1
    var j = 0
    while j < b:
        r = r * a
        j += 1
    return r

def only_spaces(line: str) -> bool:
    """Test whether a line is empty or only spaces.

    line: the text.
    returns: true if ignorable.
    """
    for ch in line:
        if ch != ' ':
            return false
    return true

def main() throws IoError:
    """Read stdin and evaluate each line.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var vars: dict[str, int] = {}
    var bad = false
    for line in lines:
        if only_spaces(line):
            continue
        var c = make_ctx()
        tokenize(line, c)
        var root = 0
        var ok = true
        try:
            root = c.parse_line()
        except ValueError as e:
            print(e.message())
            bad = true
            ok = false
        if ok:
            try:
                v = evaluate(c, root, vars)
                f = form(c, root)
                target = c.target
                if target != "":
                    vars.set(target, v)
                    print(f"{target} := {f} = {v}")
                else:
                    print(f"{f} = {v}")
            except ValueError as e:
                print(f"error: {e.message()}")
                bad = true
    if bad:
        exit(1)
```