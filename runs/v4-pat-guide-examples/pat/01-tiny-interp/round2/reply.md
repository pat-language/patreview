```pat
"""A tiny line-based interpreter: static checks first, then run the program."""

class Interp:
    """Parser arena, statement table and run state.

    toks: tokens of the line being parsed.
    pos: the parse position in toks.
    kind: expression node kinds.
    x: first operand or value of a node.
    y: second operand of a node.
    name: name or operator of a node.
    args: call argument nodes.
    sk: statement kinds.
    sline: statement line numbers.
    se: statement expression node.
    sname: statement name.
    sargs: print expressions.
    sparams: func parameters.
    sj: jump targets.
    fidx: function name to statement index.
    err: runtime error message, empty if none.
    errline: line of the runtime error.
    depth: active calls.
    """
    toks: list[str]
    pos: int
    kind: list[int]
    x: list[int]
    y: list[int]
    name: list[str]
    args: list[list[int]]
    sk: list[int]
    sline: list[int]
    se: list[int]
    sname: list[str]
    sargs: list[list[int]]
    sparams: list[list[str]]
    sj: list[int]
    fidx: dict[str, int]
    err: str
    errline: int
    depth: int

    def peek(self) -> str:
        """The current token.

        returns: the token, or an empty string at the end.
        """
        if self.pos < len(self.toks):
            return self.toks[self.pos]
        return ""

    def tok(self, i: int) -> str:
        """A token by index.

        i: the index.
        returns: the token or an empty string.
        """
        if i < len(self.toks):
            return self.toks[i]
        return ""

    def add(var self, k: int, a: int, b: int, nm: str, argv: list[int]) -> int:
        """Add an expression node.

        k: the kind.
        a: first operand.
        b: second operand.
        nm: name or operator.
        argv: call arguments.
        returns: the node index.
        """
        self.kind.append(k)
        self.x.append(a)
        self.y.append(b)
        self.name.append(nm)
        self.args.append(argv.clone())
        return len(self.kind) - 1

    def push(var self, k: int, line: int, e: int, nm: str, ex: list[int], ps: list[str]):
        """Add a statement.

        k: the kind.
        line: its line.
        e: expression node.
        nm: its name.
        ex: print expressions.
        ps: parameters.
        """
        self.sk.append(k)
        self.sline.append(line)
        self.se.append(e)
        self.sname.append(nm)
        self.sargs.append(ex.clone())
        self.sparams.append(ps.clone())
        self.sj.append(-1)

    def parse_unary(var self) -> int:
        """Parse a unary level expression.

        returns: the node, or -1 on a syntax error.
        """
        t = self.peek()
        if t == "":
            return -1
        if t == "-":
            self.pos += 1
            e = self.parse_unary()
            if e < 0:
                return -1
            return self.add(3, e, 0, "", [])
        kd = kind_of(t)
        if kd == 0:
            self.pos += 1
            val = t.parse_int().unwrap()
            return self.add(0, val, 0, "", [])
        if kd == 2:
            self.pos += 1
            if self.peek() == "(":
                self.pos += 1
                var argv: list[int] = []
                if self.peek() == ")":
                    self.pos += 1
                else:
                    while true:
                        e = self.parse_expr()
                        if e < 0:
                            return -1
                        argv.append(e)
                        p = self.peek()
                        self.pos += 1
                        if p == ",":
                            continue
                        if p == ")":
                            break
                        return -1
                return self.add(2, 0, 0, t, argv)
            return self.add(1, 0, 0, t, [])
        if t == "(":
            self.pos += 1
            e = self.parse_expr()
            if e < 0:
                return -1
            if self.peek() != ")":
                return -1
            self.pos += 1
            return e
        return -1

    def parse_product(var self) -> int:
        """Parse * / % level.

        returns: the node or -1.
        """
        var l = self.parse_unary()
        if l < 0:
            return -1
        while self.peek() == "*" or self.peek() == "/" or self.peek() == "%":
            op = self.peek()
            self.pos += 1
            r = self.parse_unary()
            if r < 0:
                return -1
            l = self.add(5, l, r, op, [])
        return l

    def parse_sum(var self) -> int:
        """Parse + - level.

        returns: the node or -1.
        """
        var l = self.parse_product()
        if l < 0:
            return -1
        while self.peek() == "+" or self.peek() == "-":
            op = self.peek()
            self.pos += 1
            r = self.parse_product()
            if r < 0:
                return -1
            l = self.add(5, l, r, op, [])
        return l

    def parse_compare(var self) -> int:
        """Parse the comparison level.

        returns: the node or -1.
        """
        l = self.parse_sum()
        if l < 0:
            return -1
        p = self.peek()
        if p == "==" or p == "!=" or p == "<" or p == "<=" or p == ">" or p == ">=":
            self.pos += 1
            r = self.parse_sum()
            if r < 0:
                return -1
            return self.add(5, l, r, p, [])
        return l

    def parse_not(var self) -> int:
        """Parse the not level.

        returns: the node or -1.
        """
        if self.peek() == "not":
            self.pos += 1
            e = self.parse_not()
            if e < 0:
                return -1
            return self.add(4, e, 0, "", [])
        return self.parse_compare()

    def parse_and(var self) -> int:
        """Parse the and level.

        returns: the node or -1.
        """
        var l = self.parse_not()
        if l < 0:
            return -1
        while self.peek() == "and":
            self.pos += 1
            r = self.parse_not()
            if r < 0:
                return -1
            l = self.add(6, l, r, "", [])
        return l

    def parse_expr(var self) -> int:
        """Parse a full expression.

        returns: the node or -1.
        """
        var l = self.parse_and()
        if l < 0:
            return -1
        while self.peek() == "or":
            self.pos += 1
            r = self.parse_and()
            if r < 0:
                return -1
            l = self.add(7, l, r, "", [])
        return l

    def parse_stmt(var self, line: int) -> bool:
        """Parse the loaded tokens as one statement and record it.

        line: the line number.
        returns: false on a syntax error.
        """
        t = self.peek()
        n = len(self.toks)
        if t == "let":
            nm = self.tok(1)
            if kind_of(nm) != 2 or self.tok(2) != "=":
                return false
            self.pos = 3
            e = self.parse_expr()
            if e < 0 or self.pos != n:
                return false
            self.push(0, line, e, nm, [], [])
            return true
        if t == "print":
            self.pos = 1
            var ex: list[int] = []
            while true:
                e = self.parse_expr()
                if e < 0:
                    return false
                ex.append(e)
                if self.peek() == ",":
                    self.pos += 1
                    continue
                break
            if self.pos != n:
                return false
            self.push(3, line, -1, "", ex, [])
            return true
        if t == "if" or t == "while" or t == "return":
            self.pos = 1
            e = self.parse_expr()
            if e < 0 or self.pos != n:
                return false
            var k = 4
            if t == "while":
                k = 7
            elif t == "return":
                k = 9
            self.push(k, line, e, "", [], [])
            return true
        if t == "else" or t == "end":
            if n != 1:
                return false
            var k = 5
            if t == "end":
                k = 6
            self.push(k, line, -1, "", [], [])
            return true
        if t == "func":
            nm = self.tok(1)
            if kind_of(nm) != 2 or self.tok(2) != "(":
                return false
            self.pos = 3
            var ps: list[str] = []
            if self.peek() == ")":
                self.pos += 1
            else:
                while true:
                    p = self.peek()
                    if kind_of(p) != 2:
                        return false
                    ps.append(p)
                    self.pos += 1
                    q = self.peek()
                    self.pos += 1
                    if q == ",":
                        continue
                    if q == ")":
                        break
                    return false
            if self.pos != n:
                return false
            self.push(8, line, -1, nm, [], ps)
            return true
        if kind_of(t) == 2:
            if self.tok(1) == "=":
                self.pos = 2
                e = self.parse_expr()
                if e < 0 or self.pos != n:
                    return false
                self.push(1, line, e, t, [], [])
                return true
            if self.tok(1) == "(":
                self.pos = 0
                e = self.parse_unary()
                if e < 0 or self.pos != n:
                    return false
                self.push(2, line, e, "", [], [])
                return true
        return false

    def fail(var self, msg: str, line: int):
        """Record a runtime error.

        msg: the message.
        line: the line.
        """
        if self.err == "":
            self.err = msg
            self.errline = line

    def eval(var self, n: int, scope: var dict[str, int], line: int) -> int:
        """Evaluate an expression node.

        n: the node.
        scope: the current scope.
        line: the statement line.
        returns: the value (0 after an error).
        """
        k = self.kind[n]
        xa = self.x[n]
        ya = self.y[n]
        if k == 0:
            return xa
        if k == 1:
            nm = self.name[n]
            if nm in scope:
                return scope[nm]
            self.fail(f"undefined variable {nm}", line)
            return 0
        if k == 3:
            v = self.eval(xa, scope, line)
            if self.err != "":
                return 0
            return -v
        if k == 4:
            v = self.eval(xa, scope, line)
            if self.err != "":
                return 0
            return 1 if v == 0 else 0
        if k == 6:
            l = self.eval(xa, scope, line)
            if self.err != "":
                return 0
            if l == 0:
                return 0
            r = self.eval(ya, scope, line)
            if self.err != "":
                return 0
            return 1 if r != 0 else 0
        if k == 7:
            l = self.eval(xa, scope, line)
            if self.err != "":
                return 0
            if l != 0:
                return 1
            r = self.eval(ya, scope, line)
            if self.err != "":
                return 0
            return 1 if r != 0 else 0
        if k == 5:
            l = self.eval(xa, scope, line)
            if self.err != "":
                return 0
            r = self.eval(ya, scope, line)
            if self.err != "":
                return 0
            op = self.name[n]
            if op == "+":
                return l + r
            if op == "-":
                return l - r
            if op == "*":
                return l * r
            if op == "/" or op == "%":
                if r == 0:
                    self.fail("division by zero", line)
                    return 0
                if op == "/":
                    return l / r
                return l - r * (l / r)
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
            return 1 if l >= r else 0
        if k == 2:
            fname = self.name[n]
            fi = self.fidx.get(fname).unwrap_or(-1)
            if fi < 0:
                self.fail(f"undefined function {fname}", line)
                return 0
            np = len(self.sparams[fi])
            na = len(self.args[n])
            if np != na:
                self.fail(f"wrong number of arguments for {fname}", line)
                return 0
            var vals: list[int] = []
            for i in range(na):
                an = self.args[n][i]
                v = self.eval(an, scope, line)
                if self.err != "":
                    return 0
                vals.append(v)
            if self.depth >= 50:
                self.fail("stack overflow", line)
                return 0
            var ns: dict[str, int] = {}
            for i in range(np):
                pname = self.sparams[fi][i]
                ns.set(pname, vals[i])
            self.depth += 1
            bodyend = self.sj[fi]
            r = self.run(fi + 1, bodyend, ns)
            self.depth -= 1
            return r
        return 0

    def run(var self, start: int, stop: int, scope: var dict[str, int]) -> int:
        """Run statements from start up to stop.

        start: first statement.
        stop: end bound, excluded.
        scope: the current scope.
        returns: the returned value, 0 if none.
        """
        var pc = start
        while pc < stop:
            if self.err != "":
                return 0
            k = self.sk[pc]
            line = self.sline[pc]
            ex = self.se[pc]
            if k == 0 or k == 1:
                v = self.eval(ex, scope, line)
                if self.err != "":
                    return 0
                nm = self.sname[pc]
                if k == 1 and nm not in scope:
                    self.fail(f"undefined variable {nm}", line)
                    return 0
                scope.set(nm, v)
                pc += 1
            elif k == 2:
                v = self.eval(ex, scope, line)
                if self.err != "":
                    return 0
                pc += 1
            elif k == 3:
                var vals: list[str] = []
                cnt = len(self.sargs[pc])
                for i in range(cnt):
                    an = self.sargs[pc][i]
                    v = self.eval(an, scope, line)
                    if self.err != "":
                        return 0
                    vals.append(str(v))
                print(" ".join(vals))
                pc += 1
            elif k == 4 or k == 7:
                v = self.eval(ex, scope, line)
                if self.err != "":
                    return 0
                if v != 0:
                    pc += 1
                else:
                    pc = self.sj[pc] + 1
            elif k == 5 or k == 8:
                pc = self.sj[pc] + 1
            elif k == 6:
                op = self.sj[pc]
                if self.sk[op] == 7:
                    pc = op
                else:
                    pc += 1
            else:
                v = self.eval(ex, scope, line)
                if self.err != "":
                    return 0
                return v
        return 0

def is_digit(c: char) -> bool:
    """Whether a char is a decimal digit.

    c: the char.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def is_word(c: char) -> bool:
    """Whether a char can be part of a word.

    c: the char.
    returns: true for letters, digits and underscore.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or is_digit(c) or c == '_'

def kind_of(t: str) -> int:
    """Classify a token.

    t: the token text.
    returns: 0 integer, 1 keyword, 2 name, 3 operator, -1 empty.
    """
    if t == "":
        return -1
    c = t[0]
    if is_digit(c):
        return 0
    if is_word(c):
        kws = ["let", "print", "if", "else", "end", "while", "func", "return", "and", "or", "not"]
        if kws.contains(t):
            return 1
        return 2
    return 3

def tokenize(s: str, out: var list[str]) -> bool:
    """Split a line into tokens.

    s: the line without comment.
    out: receives the tokens.
    returns: false on a lexical error.
    """
    cs = list(s)
    n = len(cs)
    var i = 0
    while i < n:
        c = cs[i]
        if c == ' ':
            i += 1
            continue
        if is_word(c):
            var w = ""
            while i < n and is_word(cs[i]):
                w += str(cs[i])
                i += 1
            if is_digit(w[0]):
                for d in w:
                    if not is_digit(d):
                        return false
            out.append(w)
            continue
        nxt = cs[i + 1] if i + 1 < n else ' '
        if (c == '=' or c == '!' or c == '<' or c == '>') and nxt == '=':
            out.append(str(c) + "=")
            i += 2
            continue
        if c == '!':
            return false
        if "<>=+-*/%(),".contains(str(c)):
            out.append(str(c))
            i += 1
            continue
        return false
    return true

def static_fail(line: int, msg: str):
    """Report a static error and exit with status 2.

    line: the line.
    msg: the message.
    """
    print(f"line {line}: {msg}")
    exit(2)

def main() throws IoError:
    """Check and run the program on stdin.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var ip = Interp([], 0, [], [], [], [], [], [], [], [], [], [], [], [], {}, "", 0, 0)
    var stack: list[int] = []
    var haselse: list[bool] = []
    var elsepos: list[int] = []
    for i, raw in enumerate(lines, 1):
        var text = raw
        p = text.find("#")
        if p >= 0:
            text = text[0:p]
        var toks: list[str] = []
        if not tokenize(text, toks):
            static_fail(i, "syntax error")
        if len(toks) == 0:
            continue
        ip.toks = move toks
        ip.pos = 0
        if not ip.parse_stmt(i):
            static_fail(i, "syntax error")
        idx = len(ip.sk) - 1
        k = ip.sk[idx]
        if k == 8:
            if len(stack) > 0:
                static_fail(i, "nested func")
            nm = ip.sname[idx]
            if nm in ip.fidx:
                static_fail(i, f"duplicate func {nm}")
            for a in range(len(ip.sparams[idx])):
                for b in range(a):
                    if ip.sparams[idx][a] == ip.sparams[idx][b]:
                        pn = ip.sparams[idx][a]
                        static_fail(i, f"duplicate parameter {pn}")
            ip.fidx.set(nm, idx)
            stack.append(idx)
            haselse.append(false)
            elsepos.append(-1)
        elif k == 9:
            if len(stack) == 0 or ip.sk[stack[0]] != 8:
                static_fail(i, "return outside func")
        elif k == 4 or k == 7:
            stack.append(idx)
            haselse.append(false)
            elsepos.append(-1)
        elif k == 5:
            if len(stack) == 0:
                static_fail(i, "unexpected else")
            top = len(stack) - 1
            if ip.sk[stack[top]] != 4 or haselse[top]:
                static_fail(i, "unexpected else")
            ip.sj[stack[top]] = idx
            haselse[top] = true
            elsepos[top] = idx
        elif k == 6:
            if len(stack) == 0:
                static_fail(i, "unexpected end")
            top = len(stack) - 1
            op = stack[top]
            ip.sj[idx] = op
            if ip.sk[op] == 4 and elsepos[top] >= 0:
                ip.sj[elsepos[top]] = idx
            else:
                ip.sj[op] = idx
            stack = stack[0:top]
            haselse = haselse[0:top]
            elsepos = elsepos[0:top]
    if len(stack) > 0:
        static_fail(ip.sline[stack[len(stack) - 1]], "missing end")
    var scope: dict[str, int] = {}
    total = len(ip.sk)
    r = ip.run(0, total, scope)
    if ip.err != "":
        print(f"line {ip.errline}: {ip.err}")
        exit(1)
```