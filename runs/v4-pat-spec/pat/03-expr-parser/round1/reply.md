The compiler rejected `self.eval(self.nl[i])` in `eval`. That call reads a field of `self` in its argument while `self` is mutably borrowed for the call. I now read the child indices into locals before each recursive `eval` call. I haven't compiled this version.

```pat
"""Expression parser with error columns."""

class Calc:
    """Parser and evaluator state.

    kinds: token kinds (0 int, 1 name, 2 operator, 3 bad character).
    texts: token texts.
    cols: token columns.
    pos: current token index.
    nk: node kinds (0 int, 1 name, 2 negation, 3 binary).
    nv: node integer values.
    ns: node names or operators.
    nl: left children.
    nr: right children.
    err: the current error message, empty if none.
    n: the line length.
    env: the variables.
    """
    kinds: list[int] = []
    texts: list[str] = []
    cols: list[int] = []
    pos: int = 0
    nk: list[int] = []
    nv: list[int] = []
    ns: list[str] = []
    nl: list[int] = []
    nr: list[int] = []
    err: str = ""
    n: int = 0
    env: dict[str, int] = {}

    def reset(var self, length: int):
        """Clear the per-line state.

        length: the new line's length.
        """
        self.kinds.clear()
        self.texts.clear()
        self.cols.clear()
        self.nk.clear()
        self.nv.clear()
        self.ns.clear()
        self.nl.clear()
        self.nr.clear()
        self.pos = 0
        self.err = ""
        self.n = length

    def lex(var self, s: str):
        """Split a line into tokens.

        s: the line.
        """
        n = s.byte_len()
        var i = 0
        while i < n:
            c = int(s.byte(i))
            if c == 32:
                i += 1
            elif is_digit(c):
                var j = i
                while j < n and is_digit(int(s.byte(j))):
                    j += 1
                self.kinds.append(0)
                self.texts.append(s.byte_slice(i, j))
                self.cols.append(i + 1)
                i = j
            elif is_alpha(c):
                var j = i
                while j < n and (is_alpha(int(s.byte(j))) or is_digit(int(s.byte(j)))):
                    j += 1
                self.kinds.append(1)
                self.texts.append(s.byte_slice(i, j))
                self.cols.append(i + 1)
                i = j
            else:
                t = s.byte_slice(i, i + 1)
                if "+-*/%^()=".contains(t):
                    self.kinds.append(2)
                else:
                    self.kinds.append(3)
                self.texts.append(t)
                self.cols.append(i + 1)
                i += 1

    def is_op(self, t: str) -> bool:
        """Whether the current token is the operator t.

        t: the operator text.
        returns: true if it is.
        """
        return self.pos < len(self.kinds) and self.kinds[self.pos] == 2 and self.texts[self.pos] == t

    def fail(var self):
        """Set the parse error at the current token."""
        if self.pos >= len(self.kinds):
            self.err = f"error at column {self.n + 1}: unexpected end of input"
        else:
            c = self.cols[self.pos]
            t = self.texts[self.pos]
            if self.kinds[self.pos] == 3:
                self.err = f"error at column {c}: unexpected character '{t}'"
            else:
                self.err = f"error at column {c}: unexpected token '{t}'"

    def add_node(var self, k: int, v: int, s: str, l: int, r: int) -> int:
        """Add a node.

        k: kind.
        v: value.
        s: name or operator.
        l: left child.
        r: right child.
        returns: the node index.
        """
        self.nk.append(k)
        self.nv.append(v)
        self.ns.append(s)
        self.nl.append(l)
        self.nr.append(r)
        return len(self.nk) - 1

    def parse_expr(var self) -> int:
        """Parse an expr.

        returns: the node, -1 on error.
        """
        var l = self.parse_term()
        if self.err != "":
            return -1
        while self.is_op("+") or self.is_op("-"):
            op = self.texts[self.pos]
            self.pos += 1
            r = self.parse_term()
            if self.err != "":
                return -1
            l = self.add_node(3, 0, op, l, r)
        return l

    def parse_term(var self) -> int:
        """Parse a term.

        returns: the node, -1 on error.
        """
        var l = self.parse_factor()
        if self.err != "":
            return -1
        while self.is_op("*") or self.is_op("/") or self.is_op("%"):
            op = self.texts[self.pos]
            self.pos += 1
            r = self.parse_factor()
            if self.err != "":
                return -1
            l = self.add_node(3, 0, op, l, r)
        return l

    def parse_factor(var self) -> int:
        """Parse a factor.

        returns: the node, -1 on error.
        """
        if self.is_op("-"):
            self.pos += 1
            x = self.parse_factor()
            if self.err != "":
                return -1
            return self.add_node(2, 0, "", x, -1)
        return self.parse_power()

    def parse_power(var self) -> int:
        """Parse a power.

        returns: the node, -1 on error.
        """
        a = self.parse_atom()
        if self.err != "":
            return -1
        if self.is_op("^"):
            self.pos += 1
            b = self.parse_factor()
            if self.err != "":
                return -1
            return self.add_node(3, 0, "^", a, b)
        return a

    def parse_atom(var self) -> int:
        """Parse an atom.

        returns: the node, -1 on error.
        """
        if self.pos >= len(self.kinds):
            self.fail()
            return -1
        k = self.kinds[self.pos]
        if k == 0:
            t = self.texts[self.pos]
            var v = 0
            for i in range(t.byte_len()):
                v = v * 10 + int(t.byte(i)) - 48
            self.pos += 1
            return self.add_node(0, v, "", -1, -1)
        if k == 1:
            t = self.texts[self.pos]
            self.pos += 1
            return self.add_node(1, 0, t, -1, -1)
        if self.is_op("("):
            self.pos += 1
            e = self.parse_expr()
            if self.err != "":
                return -1
            if self.is_op(")"):
                self.pos += 1
                return e
            self.fail()
            return -1
        self.fail()
        return -1

    def eval(var self, i: int) -> int:
        """Evaluate a node; errors go to err.

        i: the node.
        returns: the value, 0 on error.
        """
        k = self.nk[i]
        if k == 0:
            return self.nv[i]
        if k == 1:
            name = self.ns[i]
            if not self.env.contains(name):
                self.err = f"undefined variable {name}"
                return 0
            return self.env[name]
        li = self.nl[i]
        ri = self.nr[i]
        op = self.ns[i]
        if k == 2:
            x = self.eval(li)
            if self.err != "":
                return 0
            return -x
        a = self.eval(li)
        if self.err != "":
            return 0
        b = self.eval(ri)
        if self.err != "":
            return 0
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            if b == 0:
                self.err = "division by zero"
                return 0
            return a / b
        if op == "%":
            if b == 0:
                self.err = "division by zero"
                return 0
            return a - b * (a / b)
        if b < 0:
            self.err = "negative exponent"
            return 0
        var r = 1
        var c = 0
        while c < b:
            r = r * a
            c += 1
        return r

    def form(self, i: int) -> str:
        """The fully parenthesized form of a node.

        i: the node.
        returns: the form.
        """
        k = self.nk[i]
        if k == 0:
            return str(self.nv[i])
        if k == 1:
            return self.ns[i]
        if k == 2:
            return "(-" + self.form(self.nl[i]) + ")"
        return "(" + self.form(self.nl[i]) + " " + self.ns[i] + " " + self.form(self.nr[i]) + ")"

def is_digit(c: int) -> bool:
    """Whether c is a decimal digit code.

    c: a byte.
    returns: true for digits.
    """
    return c >= 48 and c <= 57

def is_alpha(c: int) -> bool:
    """Whether c is a letter or underscore code.

    c: a byte.
    returns: true for letters and underscore.
    """
    return (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or c == 95

def blank(s: str) -> bool:
    """Whether s is only spaces (or empty).

    s: the line.
    returns: true if blank.
    """
    for i in range(s.byte_len()):
        if s.byte(i) != 32:
            return false
    return true

def main() -> int:
    """Read lines from stdin and print forms and values.

    returns: 0 if no line failed, else 1.
    """
    text = read_file("/dev/stdin").unwrap_or("")
    lines = text.split("\n")
    var calc = Calc()
    var bad = false
    for line in lines:
        if blank(line):
            continue
        calc.reset(line.byte_len())
        calc.lex(line)
        var assign = false
        var target = ""
        if len(calc.kinds) >= 2 and calc.kinds[0] == 1 and calc.kinds[1] == 2 and calc.texts[1] == "=":
            assign = true
            target = calc.texts[0]
            calc.pos = 2
        root = calc.parse_expr()
        if calc.err == "" and calc.pos < len(calc.kinds):
            calc.fail()
        if calc.err != "":
            print(calc.err)
            bad = true
            continue
        val = calc.eval(root)
        if calc.err != "":
            print("error: " + calc.err)
            bad = true
            continue
        f = calc.form(root)
        if assign:
            calc.env.set(target, val)
            print(f"{target} := {f} = {val}")
        else:
            print(f"{f} = {val}")
    return 1 if bad else 0
```