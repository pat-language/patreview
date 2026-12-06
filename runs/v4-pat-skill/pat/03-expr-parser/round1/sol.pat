"""Expression parser and evaluator with error columns."""

class Parser:
    """Parser state for one line.

    kind: token kinds (0 int, 1 name, 2 op, 3 bad char, 4 end).
    text: token texts.
    col: token columns.
    pos: current token index.
    n: line length.
    failed: a parse error was recorded.
    msg: the parse error message.
    nk: node kinds (0 num, 1 var, 2 neg, 3 binary).
    nl: left child.
    nr: right child.
    nop: operator.
    nval: number value or variable name text.
    nform: parenthesized form.
    err: evaluation error.
    """
    kind: list[int]
    text: list[str]
    col: list[int]
    pos: int
    n: int
    failed: bool
    msg: str
    nk: list[int]
    nl: list[int]
    nr: list[int]
    nop: list[str]
    nval: list[int]
    nform: list[str]
    err: str

    def fail(var self):
        """Record a parse error at the current token."""
        if self.failed:
            return
        self.failed = true
        k = self.kind[self.pos]
        c = self.col[self.pos]
        t = self.text[self.pos]
        if k == 4:
            self.msg = f"error at column {self.n + 1}: unexpected end of input"
        elif k == 3:
            self.msg = f"error at column {c}: unexpected character '{t}'"
        else:
            self.msg = f"error at column {c}: unexpected token '{t}'"

    def is_op(self, s: str) -> bool:
        """Is the current token the operator s.

        s: operator text.
        returns: true if so.
        """
        return self.kind[self.pos] == 2 and self.text[self.pos] == s

    def add(var self, k: int, l: int, r: int, op: str, v: int, form: str) -> int:
        """Add a node.

        k: kind.
        l: left.
        r: right.
        op: operator.
        v: value.
        form: its form.
        returns: node index.
        """
        self.nk.append(k)
        self.nl.append(l)
        self.nr.append(r)
        self.nop.append(op)
        self.nval.append(v)
        self.nform.append(form)
        return len(self.nk) - 1

    def expr(var self) -> int:
        """Parse an expr.

        returns: node or -1.
        """
        var l = self.term()
        if self.failed:
            return -1
        while self.is_op("+") or self.is_op("-"):
            op = self.text[self.pos]
            self.pos += 1
            r = self.term()
            if self.failed:
                return -1
            f = f"({self.nform[l]} {op} {self.nform[r]})"
            l = self.add(3, l, r, op, 0, f)
        return l

    def term(var self) -> int:
        """Parse a term.

        returns: node or -1.
        """
        var l = self.factor()
        if self.failed:
            return -1
        while self.is_op("*") or self.is_op("/") or self.is_op("%"):
            op = self.text[self.pos]
            self.pos += 1
            r = self.factor()
            if self.failed:
                return -1
            f = f"({self.nform[l]} {op} {self.nform[r]})"
            l = self.add(3, l, r, op, 0, f)
        return l

    def factor(var self) -> int:
        """Parse a factor.

        returns: node or -1.
        """
        if self.is_op("-"):
            self.pos += 1
            x = self.factor()
            if self.failed:
                return -1
            f = f"(-{self.nform[x]})"
            return self.add(2, x, -1, "-", 0, f)
        l = self.atom()
        if self.failed:
            return -1
        if self.is_op("^"):
            self.pos += 1
            r = self.factor()
            if self.failed:
                return -1
            f = f"({self.nform[l]} ^ {self.nform[r]})"
            return self.add(3, l, r, "^", 0, f)
        return l

    def atom(var self) -> int:
        """Parse an atom.

        returns: node or -1.
        """
        k = self.kind[self.pos]
        t = self.text[self.pos]
        if k == 0:
            self.pos += 1
            var s = t
            while len(s) > 1 and s[0] == '0':
                s = s[1:]
            return self.add(0, -1, -1, "", s.parse_int().unwrap(), s)
        if k == 1:
            self.pos += 1
            return self.add(1, -1, -1, t, 0, t)
        if self.is_op("("):
            self.pos += 1
            e = self.expr()
            if self.failed:
                return -1
            if not self.is_op(")"):
                self.fail()
                return -1
            self.pos += 1
            return e
        self.fail()
        return -1

    def ev(var self, i: int, env: dict[str, int]) -> int:
        """Evaluate a node.

        i: node index.
        env: variables.
        returns: value (meaningless when err is set).
        """
        k = self.nk[i]
        if k == 0:
            return self.nval[i]
        if k == 1:
            name = self.nop[i]
            match env.get(name):
                case Some(v):
                    return v
                case None:
                    self.err = f"undefined variable {name}"
                    return 0
        if k == 2:
            li = self.nl[i]
            x = self.ev(li, env)
            if self.err != "":
                return 0
            return -x
        li = self.nl[i]
        ri = self.nr[i]
        a = self.ev(li, env)
        if self.err != "":
            return 0
        b = self.ev(ri, env)
        if self.err != "":
            return 0
        op = self.nop[i]
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "^":
            if b < 0:
                self.err = "negative exponent"
                return 0
            var r = 1
            for _ in range(b):
                r = r * a
            return r
        if b == 0:
            self.err = "division by zero"
            return 0
        if op == "/":
            return a / b
        return a - b * (a / b)

def is_digit(c: char) -> bool:
    """Is c a decimal digit.

    c: the character.
    returns: true if so.
    """
    return c >= '0' and c <= '9'

def is_start(c: char) -> bool:
    """Can c start a name.

    c: the character.
    returns: true if so.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'

def is_op_char(c: char) -> bool:
    """Is c an operator character.

    c: the character.
    returns: true if so.
    """
    return c == '+' or c == '-' or c == '*' or c == '/' or c == '%' or c == '^' or c == '(' or c == ')' or c == '='

def process(line: str, env: var dict[str, int]) -> int:
    """Handle one line and print its result.

    line: the line.
    env: variables.
    returns: 1 if an error was printed, else 0.
    """
    var p = Parser([], [], [], 0, len(line), false, "", [], [], [], [], [], [], "")
    n = len(line)
    var i = 0
    while i < n:
        c = line[i]
        if c == ' ':
            i += 1
        elif is_digit(c):
            var j = i
            while j < n and is_digit(line[j]):
                j += 1
            p.kind.append(0)
            p.text.append(line[i:j])
            p.col.append(i + 1)
            i = j
        elif is_start(c):
            var j = i
            while j < n and (is_start(line[j]) or is_digit(line[j])):
                j += 1
            p.kind.append(1)
            p.text.append(line[i:j])
            p.col.append(i + 1)
            i = j
        else:
            p.kind.append(2 if is_op_char(c) else 3)
            p.text.append(str(c))
            p.col.append(i + 1)
            i += 1
    p.kind.append(4)
    p.text.append("")
    p.col.append(n + 1)
    var target = ""
    if len(p.kind) > 2 and p.kind[0] == 1 and p.kind[1] == 2 and p.text[1] == "=":
        target = p.text[0]
        p.pos = 2
    root = p.expr()
    if not p.failed and p.kind[p.pos] != 4:
        p.fail()
    if p.failed:
        print(p.msg)
        return 1
    v = p.ev(root, env)
    if p.err != "":
        print(f"error: {p.err}")
        return 1
    form = p.nform[root]
    if target != "":
        env[target] = v
        print(f"{target} := {form} = {v}")
    else:
        print(f"{form} = {v}")
    return 0

def main() throws IoError:
    """Read stdin and evaluate each line.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    lines = text.split("\n")
    var env: dict[str, int] = {}
    var bad = 0
    for line in lines:
        if line.replace(" ", "") == "" and not ("\t" in line):
            continue
        bad += process(line, env)
    if bad > 0:
        exit(1)
