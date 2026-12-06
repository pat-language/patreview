```pat
"""A tiny line-based interpreter: static checks, then execution."""

class Stmt:
    """One parsed statement.

    kind: statement kind code.
    line: source line number.
    name: the name used by the statement.
    expr: root expression node, or -1.
    exprs: expression nodes of a print statement.
    params: parameter names of a func statement.
    elsei: index of the else statement, or -1.
    endi: index of the closing end statement, or -1.
    """
    kind: int
    line: int
    name: str
    expr: int
    exprs: list[int]
    params: list[str]
    elsei: int
    endi: int

class Machine:
    """Lexer, parser and evaluator state.

    toks: tokens of the current line.
    tk: token kinds (0 int, 1 name, 2 keyword, 3 operator).
    pos: parse position.
    bad: syntax error flag.
    nk: node kinds.
    na: node first operand.
    nb: node second operand.
    ns: node text.
    nargs: call arguments per node.
    stmts: all statements.
    funcs: function name to statement index.
    err: runtime error message.
    errline: runtime error line.
    returned: a return is in progress.
    retval: the returned value.
    depth: active calls.
    """
    toks: list[str]
    tk: list[int]
    pos: int
    bad: bool
    nk: list[int]
    na: list[int]
    nb: list[int]
    ns: list[str]
    nargs: list[list[int]]
    stmts: list[Stmt]
    funcs: dict[str, int]
    err: str
    errline: int
    returned: bool
    retval: int
    depth: int

    def at(self, t: str) -> bool:
        """Test the current token text.

        t: the text to compare with.
        returns: true when the current token equals t.
        """
        return self.pos < len(self.toks) and self.toks[self.pos] == t

    def mk(var self, k: int, a: int, b: int, s: str) -> int:
        """Create an expression node.

        k: node kind.
        a: first operand.
        b: second operand.
        s: node text.
        returns: the node index.
        """
        self.nk.append(k)
        self.na.append(a)
        self.nb.append(b)
        self.ns.append(s)
        var e: list[int] = []
        self.nargs.append(move e)
        return len(self.nk) - 1

    def add_tok(var self, w: str, k: int):
        """Append a token.

        w: its text.
        k: its kind.
        """
        self.toks.append(w)
        self.tk.append(k)

    def lex(var self, s: str) -> bool:
        """Tokenize a line.

        s: the line.
        returns: false on a lexical error.
        """
        self.toks.clear()
        self.tk.clear()
        var text = s
        cut = text.find("#")
        if cut >= 0:
            text = text[0:cut]
        cs = list(text)
        n = len(cs)
        var i = 0
        while i < n:
            c = cs[i]
            if c == ' ':
                i += 1
            elif is_word(c):
                var j = i
                var alldig = true
                var w = ""
                while j < n and is_word(cs[j]):
                    if not is_digit(cs[j]):
                        alldig = false
                    w += str(cs[j])
                    j += 1
                if is_digit(c):
                    if alldig:
                        self.add_tok(w, 0)
                    else:
                        return false
                elif is_keyword(w):
                    self.add_tok(w, 2)
                else:
                    self.add_tok(w, 1)
                i = j
            else:
                var done = false
                if i + 1 < n:
                    two = str(c) + str(cs[i + 1])
                    if two == "==" or two == "!=" or two == "<=" or two == ">=":
                        self.add_tok(two, 3)
                        i += 2
                        done = true
                if not done:
                    if is_op1(c):
                        self.add_tok(str(c), 3)
                        i += 1
                    else:
                        return false
        return true

    def expr(var self) -> int:
        """Parse an or-expression.

        returns: the node index.
        """
        var l = self.parse_and()
        while not self.bad and self.at("or"):
            self.pos += 1
            r = self.parse_and()
            l = self.mk(5, l, r, "or")
        return l

    def parse_and(var self) -> int:
        """Parse an and-expression.

        returns: the node index.
        """
        var l = self.parse_not()
        while not self.bad and self.at("and"):
            self.pos += 1
            r = self.parse_not()
            l = self.mk(5, l, r, "and")
        return l

    def parse_not(var self) -> int:
        """Parse a not-expression.

        returns: the node index.
        """
        if self.at("not"):
            self.pos += 1
            c = self.parse_not()
            return self.mk(4, c, 0, "")
        return self.parse_cmp()

    def parse_cmp(var self) -> int:
        """Parse a comparison.

        returns: the node index.
        """
        l = self.parse_sum()
        if self.bad:
            return 0
        if self.pos < len(self.toks):
            t = self.toks[self.pos]
            if t == "==" or t == "!=" or t == "<" or t == "<=" or t == ">" or t == ">=":
                self.pos += 1
                r = self.parse_sum()
                return self.mk(5, l, r, t)
        return l

    def parse_sum(var self) -> int:
        """Parse a sum.

        returns: the node index.
        """
        var l = self.parse_prod()
        while not self.bad and (self.at("+") or self.at("-")):
            op = self.toks[self.pos]
            self.pos += 1
            r = self.parse_prod()
            l = self.mk(5, l, r, op)
        return l

    def parse_prod(var self) -> int:
        """Parse a product.

        returns: the node index.
        """
        var l = self.parse_unary()
        while not self.bad and (self.at("*") or self.at("/") or self.at("%")):
            op = self.toks[self.pos]
            self.pos += 1
            r = self.parse_unary()
            l = self.mk(5, l, r, op)
        return l

    def parse_unary(var self) -> int:
        """Parse an operand.

        returns: the node index.
        """
        if self.pos >= len(self.toks):
            self.bad = true
            return 0
        t = self.toks[self.pos]
        k = self.tk[self.pos]
        if t == "-":
            self.pos += 1
            c = self.parse_unary()
            return self.mk(3, c, 0, "")
        if k == 0:
            v = t.parse_int().unwrap_or(0)
            self.pos += 1
            return self.mk(0, v, 0, "")
        if k == 1:
            self.pos += 1
            if self.at("("):
                self.pos += 1
                nid = self.mk(2, 0, 0, t)
                if self.at(")"):
                    self.pos += 1
                else:
                    var going = true
                    while going and not self.bad:
                        a = self.expr()
                        self.nargs[nid].append(a)
                        if self.at(","):
                            self.pos += 1
                        elif self.at(")"):
                            self.pos += 1
                            going = false
                        else:
                            self.bad = true
                return nid
            return self.mk(1, 0, 0, t)
        if t == "(":
            self.pos += 1
            e = self.expr()
            if self.at(")"):
                self.pos += 1
            else:
                self.bad = true
            return e
        self.bad = true
        return 0

    def parse_stmt(var self, line: int) -> Stmt:
        """Parse the tokens of one line into a statement.

        line: the line number.
        returns: the statement; kind -1 on a syntax error.
        """
        var kind = -1
        var name = ""
        var ex = -1
        var exprs: list[int] = []
        var params: list[str] = []
        self.pos = 1
        self.bad = false
        first = self.toks[0]
        fk = self.tk[0]
        if fk == 1:
            if self.at("="):
                self.pos += 1
                name = first
                kind = 1
                ex = self.expr()
            elif self.at("("):
                self.pos = 0
                kind = 2
                ex = self.parse_unary()
            else:
                self.bad = true
        elif first == "let":
            if self.pos < len(self.toks) and self.tk[self.pos] == 1:
                name = self.toks[self.pos]
                self.pos += 1
                if self.at("="):
                    self.pos += 1
                    kind = 0
                    ex = self.expr()
                else:
                    self.bad = true
            else:
                self.bad = true
        elif first == "print":
            kind = 3
            var more = true
            while more and not self.bad:
                e = self.expr()
                exprs.append(e)
                if self.at(","):
                    self.pos += 1
                else:
                    more = false
        elif first == "if":
            kind = 4
            ex = self.expr()
        elif first == "while":
            kind = 7
            ex = self.expr()
        elif first == "else":
            kind = 5
        elif first == "end":
            kind = 6
        elif first == "return":
            kind = 9
            ex = self.expr()
        elif first == "func":
            kind = 8
            if self.pos < len(self.toks) and self.tk[self.pos] == 1:
                name = self.toks[self.pos]
                self.pos += 1
                if self.at("("):
                    self.pos += 1
                    if self.at(")"):
                        self.pos += 1
                    else:
                        var going = true
                        while going and not self.bad:
                            if self.pos < len(self.toks) and self.tk[self.pos] == 1:
                                pn = self.toks[self.pos]
                                params.append(pn)
                                self.pos += 1
                                if self.at(","):
                                    self.pos += 1
                                elif self.at(")"):
                                    self.pos += 1
                                    going = false
                                else:
                                    self.bad = true
                            else:
                                self.bad = true
                else:
                    self.bad = true
            else:
                self.bad = true
        if self.bad or self.pos != len(self.toks):
            kind = -1
        return Stmt(kind, line, name, ex, move exprs, move params, -1, -1)

    def fail(var self, msg: str, line: int) -> int:
        """Record a runtime error (the first one wins).

        msg: the message.
        line: the line of the statement being run.
        returns: 0.
        """
        if self.err == "":
            self.err = msg
            self.errline = line
        return 0

    def ev(var self, n: int, line: int, sc: var dict[str, int]) -> int:
        """Evaluate an expression node.

        n: the node index.
        line: the line of the statement being run.
        sc: the current scope.
        returns: the value (0 after an error).
        """
        k = self.nk[n]
        if k == 0:
            return self.na[n]
        if k == 1:
            nm = self.ns[n]
            if nm in sc:
                return sc[nm]
            return self.fail(f"undefined variable {nm}", line)
        if k == 3:
            child = self.na[n]
            v = self.ev(child, line, sc)
            if self.err != "":
                return 0
            return -v
        if k == 4:
            child = self.na[n]
            v = self.ev(child, line, sc)
            if self.err != "":
                return 0
            return 1 if v == 0 else 0
        if k == 5:
            op = self.ns[n]
            lhs = self.na[n]
            rhs = self.nb[n]
            if op == "and":
                a = self.ev(lhs, line, sc)
                if self.err != "":
                    return 0
                if a == 0:
                    return 0
                b = self.ev(rhs, line, sc)
                if self.err != "":
                    return 0
                return 1 if b != 0 else 0
            if op == "or":
                a = self.ev(lhs, line, sc)
                if self.err != "":
                    return 0
                if a != 0:
                    return 1
                b = self.ev(rhs, line, sc)
                if self.err != "":
                    return 0
                return 1 if b != 0 else 0
            l = self.ev(lhs, line, sc)
            if self.err != "":
                return 0
            r = self.ev(rhs, line, sc)
            if self.err != "":
                return 0
            if op == "+":
                return l + r
            if op == "-":
                return l - r
            if op == "*":
                return l * r
            if op == "/":
                if r == 0:
                    return self.fail("division by zero", line)
                return l / r
            if op == "%":
                if r == 0:
                    return self.fail("division by zero", line)
                return l % r
            if op == "==":
                return 1 if l == r else 0
            if op == "!=":
                return 1 if l != r else 0
            if op == "<":
                return 1 if l < r else 0
            if op == "<=":
                return 1 if l <= r else 0
            if op == ">":
                return 1 if l > r else 0
            if op == ">=":
                return 1 if l >= r else 0
            return 0
        if k == 2:
            name = self.ns[n]
            if not (name in self.funcs):
                return self.fail(f"undefined function {name}", line)
            fi = self.funcs[name]
            np = len(self.stmts[fi].params)
            cnt = len(self.nargs[n])
            if np != cnt:
                return self.fail(f"wrong number of arguments for {name}", line)
            var vals: list[int] = []
            var j = 0
            while j < cnt and self.err == "":
                a = self.nargs[n][j]
                v = self.ev(a, line, sc)
                vals.append(v)
                j += 1
            if self.err != "":
                return 0
            if self.depth >= 50:
                return self.fail("stack overflow", line)
            var nsc: dict[str, int] = {}
            for q in range(np):
                pname = self.stmts[fi].params[q]
                nsc[pname] = vals[q]
            lo = fi + 1
            hi = self.stmts[fi].endi
            self.depth += 1
            self.exec_range(lo, hi, nsc)
            self.depth -= 1
            if self.err != "":
                return 0
            if self.returned:
                self.returned = false
                return self.retval
            return 0
        return 0

    def exec_range(var self, lo: int, hi: int, sc: var dict[str, int]):
        """Run statements from lo up to hi (exclusive).

        lo: first statement index.
        hi: end statement index, excluded.
        sc: the current scope.
        """
        var i = lo
        while i < hi:
            if self.err != "" or self.returned:
                return
            kind = self.stmts[i].kind
            line = self.stmts[i].line
            exn = self.stmts[i].expr
            if kind == 0:
                v = self.ev(exn, line, sc)
                if self.err == "":
                    nm = self.stmts[i].name
                    sc[nm] = v
                i += 1
            elif kind == 1:
                v = self.ev(exn, line, sc)
                if self.err == "":
                    nm = self.stmts[i].name
                    if nm in sc:
                        sc[nm] = v
                    else:
                        ignored = self.fail(f"undefined variable {nm}", line)
                i += 1
            elif kind == 2:
                ignored = self.ev(exn, line, sc)
                i += 1
            elif kind == 3:
                var parts: list[str] = []
                cnt = len(self.stmts[i].exprs)
                var j = 0
                while j < cnt and self.err == "":
                    a = self.stmts[i].exprs[j]
                    v = self.ev(a, line, sc)
                    if self.err == "":
                        parts.append(str(v))
                    j += 1
                if self.err == "":
                    print(" ".join(parts))
                i += 1
            elif kind == 4:
                c = self.ev(exn, line, sc)
                if self.err == "":
                    ei = self.stmts[i].elsei
                    en = self.stmts[i].endi
                    if c != 0:
                        var top = en
                        if ei != -1:
                            top = ei
                        self.exec_range(i + 1, top, sc)
                    elif ei != -1:
                        self.exec_range(ei + 1, en, sc)
                i = self.stmts[i].endi + 1
            elif kind == 7:
                en = self.stmts[i].endi
                var going = true
                while going:
                    c = self.ev(exn, line, sc)
                    if self.err != "" or c == 0:
                        going = false
                    else:
                        self.exec_range(i + 1, en, sc)
                        if self.err != "" or self.returned:
                            going = false
                i = en + 1
            elif kind == 8:
                i = self.stmts[i].endi + 1
            elif kind == 9:
                v = self.ev(exn, line, sc)
                if self.err == "":
                    self.retval = v
                    self.returned = true
                i += 1
            else:
                i += 1

def is_digit(c: char) -> bool:
    """Test for a decimal digit.

    c: the character.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def is_word(c: char) -> bool:
    """Test for a word character.

    c: the character.
    returns: true for a letter, digit or underscore.
    """
    return (c >= '0' and c <= '9') or (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'

def is_op1(c: char) -> bool:
    """Test for a one-character operator.

    c: the character.
    returns: true for one of < > = + - * / % ( ) and comma.
    """
    return c == '<' or c == '>' or c == '=' or c == '+' or c == '-' or c == '*' or c == '/' or c == '%' or c == '(' or c == ')' or c == ','

def is_keyword(w: str) -> bool:
    """Test for a keyword.

    w: the word.
    returns: true for a keyword.
    """
    return w == "let" or w == "print" or w == "if" or w == "else" or w == "end" or w == "while" or w == "func" or w == "return" or w == "and" or w == "or" or w == "not"

def make_machine() -> Machine:
    """Build an empty machine.

    returns: the machine.
    """
    var toks: list[str] = []
    var tk: list[int] = []
    var nk: list[int] = []
    var na: list[int] = []
    var nb: list[int] = []
    var ns: list[str] = []
    var nargs: list[list[int]] = []
    var stmts: list[Stmt] = []
    var funcs: dict[str, int] = {}
    return Machine(move toks, move tk, 0, false, move nk, move na, move nb, move ns, move nargs, move stmts, move funcs, "", 0, false, 0, 0)

def static_error(n: int, msg: str):
    """Report a static error and exit with status 2.

    n: the line number.
    msg: the message.
    """
    print(f"line {n}: {msg}")
    exit(2)

def main() throws IoError:
    """Check and run the program read from stdin.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var m = make_machine()
    var bk: list[int] = []
    var n = 0
    for text in lines:
        n += 1
        ok = m.lex(text)
        if not ok:
            static_error(n, "syntax error")
        if len(m.toks) > 0:
            st = m.parse_stmt(n)
            kind = st.kind
            name = st.name
            idx = len(m.stmts)
            if kind == -1:
                static_error(n, "syntax error")
            if kind == 8:
                if len(bk) > 0:
                    static_error(n, "nested func")
                if name in m.funcs:
                    static_error(n, f"duplicate func {name}")
                var dup = ""
                for j in range(len(st.params)):
                    p = st.params[j]
                    for q in range(j):
                        if st.params[q] == p and dup == "":
                            dup = p
                if dup != "":
                    static_error(n, f"duplicate parameter {dup}")
                m.funcs[name] = idx
            if kind == 9:
                if len(bk) == 0 or m.stmts[bk[0]].kind != 8:
                    static_error(n, "return outside func")
            if kind == 5:
                if len(bk) == 0:
                    static_error(n, "unexpected else")
                else:
                    top = bk[len(bk) - 1]
                    if m.stmts[top].kind != 4 or m.stmts[top].elsei != -1:
                        static_error(n, "unexpected else")
                    else:
                        m.stmts[top].elsei = idx
            if kind == 6:
                if len(bk) == 0:
                    static_error(n, "unexpected end")
                else:
                    top = bk.pop().unwrap_or(0)
                    m.stmts[top].endi = idx
            m.stmts.append(move st)
            if kind == 4 or kind == 7 or kind == 8:
                bk.append(idx)
    if len(bk) > 0:
        top = bk[len(bk) - 1]
        ln = m.stmts[top].line
        static_error(ln, "missing end")
    var sc: dict[str, int] = {}
    total = len(m.stmts)
    m.exec_range(0, total, sc)
    if m.err != "":
        print(f"line {m.errline}: {m.err}")
        exit(1)
```