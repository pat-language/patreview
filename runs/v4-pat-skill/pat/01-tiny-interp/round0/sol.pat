"""Tiny line-based language checker and interpreter."""

LET = 0
ASSIGN = 1
CALL = 2
PRINT = 3
IF = 4
ELSE = 5
END = 6
WHILE = 7
FUNC = 8
RET = 9

def is_word_char(c: char) -> bool:
    """Tell whether a character can be part of a word.

    c: the character.
    returns: true for letters, digits and underscore.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'

def is_digit(c: char) -> bool:
    """Tell whether a character is a digit.

    c: the character.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

class Interp:
    """Parser state, program and run state.

    tt: token texts.
    tk: token kinds (0 int, 1 name, 2 keyword, 3 operator).
    pos: parse position.
    nk: node kinds.
    na: node first operand.
    nb: node second operand.
    nc: node operator code.
    ns: node name.
    nargs: node call arguments.
    cex: expressions of the statement being parsed.
    cname: its name.
    cparams: its parameters.
    sk: statement kinds.
    sl: statement lines.
    sexprs: statement expressions.
    sname: statement names.
    sparams: statement parameters.
    send: matching end index.
    selse: matching else index.
    sopen: for an end, its opener.
    funcs: function name to statement index.
    err: runtime error message.
    errline: runtime error line.
    depth: active calls.
    """
    tt: list[str] = []
    tk: list[int] = []
    pos: int = 0
    nk: list[int] = []
    na: list[int] = []
    nb: list[int] = []
    nc: list[int] = []
    ns: list[str] = []
    nargs: list[list[int]] = []
    cex: list[int] = []
    cname: str = ""
    cparams: list[str] = []
    sk: list[int] = []
    sl: list[int] = []
    sexprs: list[list[int]] = []
    sname: list[str] = []
    sparams: list[list[str]] = []
    send: list[int] = []
    selse: list[int] = []
    sopen: list[int] = []
    funcs: dict[str, int] = {}
    err: str = ""
    errline: int = 0
    depth: int = 0

    def add(var self, k: int, a: int, b: int, c: int, s: str, args: list[int]) -> int:
        """Add an expression node.

        k: kind.
        a: first operand or value.
        b: second operand.
        c: operator code.
        s: name.
        args: call arguments.
        returns: the node index.
        """
        self.nk.append(k)
        self.na.append(a)
        self.nb.append(b)
        self.nc.append(c)
        self.ns.append(s)
        self.nargs.append(args.clone())
        return len(self.nk) - 1

    def tokenize(var self, line: str) -> bool:
        """Split a line into tokens.

        line: the text without comment.
        returns: false on a syntax error.
        """
        self.tt = []
        self.tk = []
        self.pos = 0
        cs = list(line)
        n = len(cs)
        var i = 0
        while i < n:
            c = cs[i]
            if c == ' ':
                i += 1
            elif is_word_char(c):
                var j = i
                var alldig = true
                while j < n and is_word_char(cs[j]):
                    if not is_digit(cs[j]):
                        alldig = false
                    j += 1
                word = line[i:j]
                if alldig:
                    self.tt.append(word)
                    self.tk.append(0)
                elif is_digit(c):
                    return false
                elif word in ["let", "print", "if", "else", "end", "while", "func", "return", "and", "or", "not"]:
                    self.tt.append(word)
                    self.tk.append(2)
                else:
                    self.tt.append(word)
                    self.tk.append(1)
                i = j
            else:
                var two = ""
                if i + 1 < n:
                    two = line[i:i + 2]
                if two in ["==", "!=", "<=", ">="]:
                    self.tt.append(two)
                    self.tk.append(3)
                    i += 2
                elif "<>=+-*/%(),".contains(str(c)):
                    self.tt.append(str(c))
                    self.tk.append(3)
                    i += 1
                else:
                    return false
        return true

    def at(self, kind: int, t: str) -> bool:
        """Test the current token.

        kind: token kind.
        t: token text.
        returns: true if it matches.
        """
        return self.pos < len(self.tt) and self.tk[self.pos] == kind and self.tt[self.pos] == t

    def parse_expr(var self) -> int:
        """Parse an or-expression.

        returns: node or -1.
        """
        var l = self.parse_and()
        while l >= 0 and self.at(2, "or"):
            self.pos += 1
            r = self.parse_and()
            if r < 0:
                return -1
            l = self.add(5, l, r, 10, "", [])
        return l

    def parse_and(var self) -> int:
        """Parse an and-expression.

        returns: node or -1.
        """
        var l = self.parse_not()
        while l >= 0 and self.at(2, "and"):
            self.pos += 1
            r = self.parse_not()
            if r < 0:
                return -1
            l = self.add(5, l, r, 11, "", [])
        return l

    def parse_not(var self) -> int:
        """Parse a not-expression.

        returns: node or -1.
        """
        if self.at(2, "not"):
            self.pos += 1
            x = self.parse_not()
            if x < 0:
                return -1
            return self.add(4, x, 0, 0, "", [])
        l = self.parse_sum()
        if l < 0:
            return -1
        ops = ["==", "!=", "<", "<=", ">", ">="]
        for i in range(6):
            if self.at(3, ops[i]):
                self.pos += 1
                r = self.parse_sum()
                if r < 0:
                    return -1
                return self.add(5, l, r, 20 + i, "", [])
        return l

    def parse_sum(var self) -> int:
        """Parse a sum.

        returns: node or -1.
        """
        var l = self.parse_product()
        while l >= 0 and (self.at(3, "+") or self.at(3, "-")):
            var code = 30
            if self.at(3, "-"):
                code = 31
            self.pos += 1
            r = self.parse_product()
            if r < 0:
                return -1
            l = self.add(5, l, r, code, "", [])
        return l

    def parse_product(var self) -> int:
        """Parse a product.

        returns: node or -1.
        """
        var l = self.parse_unary()
        while l >= 0 and (self.at(3, "*") or self.at(3, "/") or self.at(3, "%")):
            var code = 32
            if self.at(3, "/"):
                code = 33
            elif self.at(3, "%"):
                code = 34
            self.pos += 1
            r = self.parse_unary()
            if r < 0:
                return -1
            l = self.add(5, l, r, code, "", [])
        return l

    def parse_unary(var self) -> int:
        """Parse an operand.

        returns: node or -1.
        """
        if self.pos >= len(self.tt):
            return -1
        k = self.tk[self.pos]
        t = self.tt[self.pos]
        if k == 3 and t == "-":
            self.pos += 1
            x = self.parse_unary()
            if x < 0:
                return -1
            return self.add(3, x, 0, 0, "", [])
        if k == 0:
            self.pos += 1
            return self.add(0, t.parse_int().unwrap(), 0, 0, "", [])
        if k == 1:
            self.pos += 1
            if self.at(3, "("):
                self.pos += 1
                var args: list[int] = []
                if self.at(3, ")"):
                    self.pos += 1
                    return self.add(2, 0, 0, 0, t, args)
                while true:
                    e = self.parse_expr()
                    if e < 0:
                        return -1
                    args.append(e)
                    if self.at(3, ","):
                        self.pos += 1
                    elif self.at(3, ")"):
                        self.pos += 1
                        break
                    else:
                        return -1
                return self.add(2, 0, 0, 0, t, args)
            return self.add(1, 0, 0, 0, t, [])
        if k == 3 and t == "(":
            self.pos += 1
            e = self.parse_expr()
            if e < 0 or not self.at(3, ")"):
                return -1
            self.pos += 1
            return e
        return -1

    def done(self) -> bool:
        """Tell whether all tokens are used.

        returns: true at the end.
        """
        return self.pos == len(self.tt)

    def parse_stmt(var self) -> int:
        """Parse the tokenized line as a statement.

        returns: the statement kind, or -1 on a syntax error.
        """
        self.cex = []
        self.cname = ""
        self.cparams = []
        n = len(self.tt)
        k = self.tk[0]
        t = self.tt[0]
        if k == 2:
            if t == "let":
                if n < 4 or self.tk[1] != 1 or not (self.tk[2] == 3 and self.tt[2] == "="):
                    return -1
                self.cname = self.tt[1]
                self.pos = 3
                e = self.parse_expr()
                if e < 0 or not self.done():
                    return -1
                self.cex.append(e)
                return LET
            if t == "print":
                self.pos = 1
                while true:
                    e = self.parse_expr()
                    if e < 0:
                        return -1
                    self.cex.append(e)
                    if self.at(3, ","):
                        self.pos += 1
                    else:
                        break
                if not self.done():
                    return -1
                return PRINT
            if t == "if" or t == "while" or t == "return":
                self.pos = 1
                e = self.parse_expr()
                if e < 0 or not self.done():
                    return -1
                self.cex.append(e)
                if t == "if":
                    return IF
                if t == "while":
                    return WHILE
                return RET
            if t == "else" and n == 1:
                return ELSE
            if t == "end" and n == 1:
                return END
            if t == "func":
                if n < 4 or self.tk[1] != 1 or not self.at_pos(2, "("):
                    return -1
                self.cname = self.tt[1]
                self.pos = 3
                if self.at(3, ")"):
                    self.pos += 1
                else:
                    while true:
                        if self.pos >= n or self.tk[self.pos] != 1:
                            return -1
                        self.cparams.append(self.tt[self.pos])
                        self.pos += 1
                        if self.at(3, ","):
                            self.pos += 1
                        elif self.at(3, ")"):
                            self.pos += 1
                            break
                        else:
                            return -1
                if not self.done():
                    return -1
                return FUNC
            return -1
        if k == 1:
            if n >= 2 and self.tk[1] == 3 and self.tt[1] == "=":
                self.cname = t
                self.pos = 2
                e = self.parse_expr()
                if e < 0 or not self.done():
                    return -1
                self.cex.append(e)
                return ASSIGN
            if n >= 2 and self.tk[1] == 3 and self.tt[1] == "(":
                e = self.parse_unary()
                if e < 0 or not self.done():
                    return -1
                self.cex.append(e)
                return CALL
        return -1

    def at_pos(self, i: int, t: str) -> bool:
        """Test an operator at a given token index.

        i: the index.
        t: the operator text.
        returns: true if it matches.
        """
        return i < len(self.tt) and self.tk[i] == 3 and self.tt[i] == t

    def eval(var self, n: int, sc: var dict[str, int]) -> int:
        """Evaluate an expression.

        n: the node.
        sc: the current scope.
        returns: the value (0 after an error).
        """
        k = self.nk[n]
        if k == 0:
            return self.na[n]
        if k == 1:
            name = self.ns[n]
            match sc.get(name):
                case Some(v):
                    return v
                case None:
                    self.err = f"undefined variable {name}"
                    return 0
        if k == 3:
            x3 = self.na[n]
            v3 = self.eval(x3, sc)
            return -v3
        if k == 4:
            x4 = self.na[n]
            v = self.eval(x4, sc)
            if self.err != "":
                return 0
            if v == 0:
                return 1
            return 0
        if k == 2:
            return self.call(n, sc)
        op = self.nc[n]
        la = self.na[n]
        a = self.eval(la, sc)
        if self.err != "":
            return 0
        if op == 10:
            if a != 0:
                return 1
            rb = self.nb[n]
            b = self.eval(rb, sc)
            if b != 0:
                return 1
            return 0
        if op == 11:
            if a == 0:
                return 0
            rb = self.nb[n]
            b = self.eval(rb, sc)
            if b != 0:
                return 1
            return 0
        rb2 = self.nb[n]
        b = self.eval(rb2, sc)
        if self.err != "":
            return 0
        if op == 20:
            return 1 if a == b else 0
        if op == 21:
            return 1 if a != b else 0
        if op == 22:
            return 1 if a < b else 0
        if op == 23:
            return 1 if a <= b else 0
        if op == 24:
            return 1 if a > b else 0
        if op == 25:
            return 1 if a >= b else 0
        if op == 30:
            return a + b
        if op == 31:
            return a - b
        if op == 32:
            return a * b
        if b == 0:
            self.err = "division by zero"
            return 0
        if op == 33:
            return a / b
        return a % b

    def call(var self, n: int, sc: var dict[str, int]) -> int:
        """Evaluate a call.

        n: the call node.
        sc: the caller scope.
        returns: the result (0 after an error).
        """
        name = self.ns[n]
        var idx = -1
        match self.funcs.get(name):
            case Some(v):
                idx = v
            case None:
                self.err = f"undefined function {name}"
                return 0
        ps = self.sparams[idx].clone()
        na = len(self.nargs[n])
        if na != len(ps):
            self.err = f"wrong number of arguments for {name}"
            return 0
        var ns: dict[str, int] = {}
        for i in range(na):
            a = self.nargs[n][i]
            v = self.eval(a, sc)
            if self.err != "":
                return 0
            ns[ps[i]] = v
        if self.depth >= 50:
            self.err = "stack overflow"
            return 0
        self.depth += 1
        stop = self.send[idx]
        r = self.run(idx + 1, stop, ns)
        self.depth -= 1
        return r

    def run(var self, start: int, stop: int, sc: var dict[str, int]) -> int:
        """Run statements.

        start: first statement.
        stop: end bound, excluded.
        sc: the scope.
        returns: the returned value, 0 if none.
        """
        var p = start
        while p < stop:
            k = self.sk[p]
            line = self.sl[p]
            var np = p + 1
            if k == LET:
                ex = self.sexprs[p][0]
                v = self.eval(ex, sc)
                if self.err == "":
                    sc[self.sname[p]] = v
            elif k == ASSIGN:
                ex = self.sexprs[p][0]
                v = self.eval(ex, sc)
                if self.err == "":
                    name = self.sname[p]
                    if name in sc:
                        sc[name] = v
                    else:
                        self.err = f"undefined variable {name}"
            elif k == CALL:
                ex = self.sexprs[p][0]
                v = self.eval(ex, sc)
            elif k == PRINT:
                var vals: list[str] = []
                for i in range(len(self.sexprs[p])):
                    ex = self.sexprs[p][i]
                    v = self.eval(ex, sc)
                    if self.err != "":
                        break
                    vals.append(str(v))
                if self.err == "":
                    print(" ".join(vals))
            elif k == IF:
                ex = self.sexprs[p][0]
                v = self.eval(ex, sc)
                if self.err == "" and v == 0:
                    if self.selse[p] >= 0:
                        np = self.selse[p] + 1
                    else:
                        np = self.send[p] + 1
            elif k == WHILE:
                ex = self.sexprs[p][0]
                v = self.eval(ex, sc)
                if self.err == "" and v == 0:
                    np = self.send[p] + 1
            elif k == ELSE:
                np = self.send[p] + 1
            elif k == END:
                o = self.sopen[p]
                if self.sk[o] == WHILE:
                    np = o
            elif k == FUNC:
                np = self.send[p] + 1
            elif k == RET:
                ex = self.sexprs[p][0]
                v = self.eval(ex, sc)
                if self.err == "":
                    return v
            if self.err != "":
                if self.errline == 0:
                    self.errline = line
                return 0
            p = np
        return 0

    def check(var self, n: int, k: int, idx: int, stack: var list[int]) -> str:
        """Run the static checks of a parsed statement.

        n: the line number.
        k: the statement kind.
        idx: the index the statement will have.
        stack: open blocks.
        returns: an error message or an empty string.
        """
        if k == FUNC:
            if len(stack) > 0:
                return f"line {n}: nested func"
            if self.cname in self.funcs:
                return f"line {n}: duplicate func {self.cname}"
            for i in range(len(self.cparams)):
                for j in range(i):
                    if self.cparams[j] == self.cparams[i]:
                        return f"line {n}: duplicate parameter {self.cparams[i]}"
            self.funcs[self.cname] = idx
            stack.append(idx)
        elif k == IF or k == WHILE:
            stack.append(idx)
        elif k == RET:
            if len(stack) == 0 or self.sk[stack[0]] != FUNC:
                return f"line {n}: return outside func"
        elif k == ELSE:
            if len(stack) == 0:
                return f"line {n}: unexpected else"
            t = stack[len(stack) - 1]
            if self.sk[t] != IF or self.selse[t] >= 0:
                return f"line {n}: unexpected else"
            self.selse[t] = idx
        elif k == END:
            if len(stack) == 0:
                return f"line {n}: unexpected end"
            t = stack.pop().unwrap()
            self.send[t] = idx
            if self.sk[t] == IF and self.selse[t] >= 0:
                self.send[self.selse[t]] = idx
            self.sopen.append(t)
            return ""
        self.sopen.append(-1)
        return ""

def main():
    """Read a program from stdin, check it and run it."""
    lines = open("/dev/stdin", "r").unwrap().lines().unwrap()
    var it = Interp()
    var stack: list[int] = []
    for ln, raw in enumerate(lines, 1):
        var line = raw
        h = line.find("#")
        if h >= 0:
            line = line[0:h]
        if line.trim() == "":
            continue
        if not it.tokenize(line):
            print(f"line {ln}: syntax error")
            exit(2)
        k = it.parse_stmt()
        if k < 0:
            print(f"line {ln}: syntax error")
            exit(2)
        idx = len(it.sk)
        it.sk.append(k)
        it.sl.append(ln)
        it.sexprs.append(it.cex.clone())
        it.sname.append(it.cname)
        it.sparams.append(it.cparams.clone())
        it.send.append(-1)
        it.selse.append(-1)
        msg = it.check(ln, k, idx, stack)
        if msg != "":
            print(msg)
            exit(2)
    if len(stack) > 0:
        print(f"line {it.sl[stack[len(stack) - 1]]}: missing end")
        exit(2)
    var sc: dict[str, int] = {}
    it.run(0, len(it.sk), sc)
    if it.err != "":
        print(f"line {it.errline}: {it.err}")
        exit(1)
