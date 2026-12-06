The compiler error points at a statement that starts with `fn`, which is a reserved keyword in pat. I used it as a local name in `parse_stmt` (`fn = self.peek()`). I renamed it to `fname`; nothing else changed. I haven't recompiled, so I can't confirm that was the only problem.

```pat
"""A tiny line-based language: static checker and interpreter."""

from std.gzip import gz_open


def is_digit(c: char) -> bool:
    """Tell whether a character is a decimal digit.

    c: the character.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'


def is_alpha(c: char) -> bool:
    """Tell whether a character is a letter or underscore.

    c: the character.
    returns: true for A-Z, a-z, _.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'


def is_wordc(c: char) -> bool:
    """Tell whether a character may be part of a word.

    c: the character.
    returns: true for letters, digits and underscore.
    """
    return is_alpha(c) or is_digit(c)


def is_kw(t: str) -> bool:
    """Tell whether a token is a keyword.

    t: the token.
    returns: true for keywords.
    """
    return t in ["let", "print", "if", "else", "end", "while", "func", "return", "and", "or", "not"]


def is_name(t: str) -> bool:
    """Tell whether a token is a name.

    t: the token.
    returns: true for a non-keyword word starting with a letter or underscore.
    """
    if t == "":
        return false
    c = t[0]
    return is_alpha(c) and not is_kw(t)


def cmp_op(t: str) -> int:
    """Map a comparison token to its operation code.

    t: the token.
    returns: 5 to 10, or -1 when it is no comparison.
    """
    if t == "==":
        return 5
    if t == "!=":
        return 6
    if t == "<":
        return 7
    if t == "<=":
        return 8
    if t == ">":
        return 9
    if t == ">=":
        return 10
    return -1


class M:
    """The whole machine: parser, program and run state.

    toks: the tokens of the current line.
    pos: the position in the tokens.
    bad: a syntax error was met.
    """
    toks: list[str] = []
    pos: int = 0
    bad: bool = false
    ak: list[int] = []
    an: list[int] = []
    asn: list[str] = []
    akids: list[list[int]] = []
    sk: list[int] = []
    sname: list[str] = []
    sexpr: list[int] = []
    sargs: list[list[int]] = []
    sparams: list[list[str]] = []
    sline: list[int] = []
    jmp: list[int] = []
    hadelse: list[bool] = []
    elsei: list[int] = []
    ck: int = 0
    cname: str = ""
    cexpr: int = -1
    cargs: list[int] = []
    cparams: list[str] = []
    funcs: dict[str, int] = {}
    vars: dict[str, int] = {}
    cur: int = 0
    nframes: int = 0
    depth: int = 0
    err: str = ""
    errline: int = 0
    curline: int = 0
    returning: bool = false
    retval: int = 0

    def peek(self) -> str:
        """The current token.

        returns: the token, or the empty string at the end.
        """
        if self.pos < len(self.toks):
            return self.toks[self.pos]
        return ""

    def at_end(self) -> bool:
        """Tell whether every token was used.

        returns: true at the end of the line.
        """
        return self.pos >= len(self.toks)

    def mk(var self, k: int, n: int, s: str, ks: own list[int]) -> int:
        """Add an expression node.

        k: the node kind.
        n: its number.
        s: its name.
        ks: its children.
        returns: the node index.
        """
        self.ak.append(k)
        self.an.append(n)
        self.asn.append(s)
        self.akids.append(move ks)
        return len(self.ak) - 1

    def unary(var self) -> int:
        """Parse the tightest level.

        returns: the node index, -1 on error.
        """
        t = self.peek()
        if t == "-":
            self.pos += 1
            k = self.unary()
            if self.bad:
                return -1
            return self.mk(3, 0, "", [k])
        if t == "(":
            self.pos += 1
            e = self.p_expr()
            if self.bad:
                return -1
            if self.peek() != ")":
                self.bad = true
                return -1
            self.pos += 1
            return e
        if t == "":
            self.bad = true
            return -1
        c = t[0]
        if is_digit(c):
            self.pos += 1
            iv = t.parse_int().unwrap()
            return self.mk(0, iv, "", [])
        if is_name(t):
            self.pos += 1
            if self.peek() == "(":
                self.pos += 1
                var args: list[int] = []
                if self.peek() == ")":
                    self.pos += 1
                else:
                    while true:
                        a = self.p_expr()
                        if self.bad:
                            return -1
                        args.append(a)
                        if self.peek() == ",":
                            self.pos += 1
                        elif self.peek() == ")":
                            self.pos += 1
                            break
                        else:
                            self.bad = true
                            return -1
                return self.mk(2, 0, t, move args)
            return self.mk(1, 0, t, [])
        self.bad = true
        return -1

    def p_prod(var self) -> int:
        """Parse a product level.

        returns: the node index.
        """
        var l = self.unary()
        while not self.bad:
            t = self.peek()
            var op = -1
            if t == "*":
                op = 2
            elif t == "/":
                op = 3
            elif t == "%":
                op = 4
            if op < 0:
                break
            self.pos += 1
            r = self.unary()
            if self.bad:
                return -1
            l = self.mk(5, op, "", [l, r])
        return l

    def p_sum(var self) -> int:
        """Parse a sum level.

        returns: the node index.
        """
        var l = self.p_prod()
        while not self.bad:
            t = self.peek()
            var op = -1
            if t == "+":
                op = 0
            elif t == "-":
                op = 1
            if op < 0:
                break
            self.pos += 1
            r = self.p_prod()
            if self.bad:
                return -1
            l = self.mk(5, op, "", [l, r])
        return l

    def compare(var self) -> int:
        """Parse a comparison level.

        returns: the node index.
        """
        l = self.p_sum()
        if self.bad:
            return -1
        t = self.peek()
        c = cmp_op(t)
        if c < 0:
            return l
        self.pos += 1
        r = self.p_sum()
        if self.bad:
            return -1
        return self.mk(5, c, "", [l, r])

    def p_not(var self) -> int:
        """Parse a not level.

        returns: the node index.
        """
        if self.peek() == "not":
            self.pos += 1
            k = self.p_not()
            if self.bad:
                return -1
            return self.mk(4, 0, "", [k])
        return self.compare()

    def p_and(var self) -> int:
        """Parse an and level.

        returns: the node index.
        """
        var l = self.p_not()
        while not self.bad and self.peek() == "and":
            self.pos += 1
            r = self.p_not()
            if self.bad:
                return -1
            l = self.mk(6, 0, "", [l, r])
        return l

    def p_expr(var self) -> int:
        """Parse an expression.

        returns: the node index.
        """
        var l = self.p_and()
        while not self.bad and self.peek() == "or":
            self.pos += 1
            r = self.p_and()
            if self.bad:
                return -1
            l = self.mk(7, 0, "", [l, r])
        return l

    def parse_stmt(var self) -> bool:
        """Parse the tokens of the line as one statement.

        returns: true when they form a statement.
        """
        self.cargs.clear()
        self.cparams.clear()
        self.cname = ""
        self.cexpr = -1
        t = self.peek()
        if t == "let":
            self.pos += 1
            nm = self.peek()
            if not is_name(nm):
                return false
            self.pos += 1
            if self.peek() != "=":
                return false
            self.pos += 1
            e = self.p_expr()
            if self.bad:
                return false
            self.cname = nm
            self.cexpr = e
            self.ck = 0
            return self.at_end()
        if t == "print":
            self.pos += 1
            while true:
                e2 = self.p_expr()
                if self.bad:
                    return false
                self.cargs.append(e2)
                if self.peek() == ",":
                    self.pos += 1
                else:
                    break
            self.ck = 3
            return self.at_end()
        if t == "if" or t == "while":
            self.pos += 1
            e3 = self.p_expr()
            if self.bad:
                return false
            self.cexpr = e3
            if t == "if":
                self.ck = 4
            else:
                self.ck = 7
            return self.at_end()
        if t == "else":
            self.pos += 1
            self.ck = 5
            return self.at_end()
        if t == "end":
            self.pos += 1
            self.ck = 6
            return self.at_end()
        if t == "func":
            self.pos += 1
            fname = self.peek()
            if not is_name(fname):
                return false
            self.pos += 1
            if self.peek() != "(":
                return false
            self.pos += 1
            if self.peek() == ")":
                self.pos += 1
            else:
                while true:
                    pn = self.peek()
                    if not is_name(pn):
                        return false
                    self.pos += 1
                    self.cparams.append(pn)
                    if self.peek() == ",":
                        self.pos += 1
                    elif self.peek() == ")":
                        self.pos += 1
                        break
                    else:
                        return false
            self.cname = fname
            self.ck = 8
            return self.at_end()
        if t == "return":
            self.pos += 1
            e4 = self.p_expr()
            if self.bad:
                return false
            self.cexpr = e4
            self.ck = 9
            return self.at_end()
        if is_name(t):
            var nxt = ""
            if len(self.toks) > 1:
                nxt = self.toks[1]
            if nxt == "=":
                self.pos = 2
                e5 = self.p_expr()
                if self.bad:
                    return false
                self.cname = t
                self.cexpr = e5
                self.ck = 1
                return self.at_end()
            if nxt == "(":
                e6 = self.unary()
                if self.bad:
                    return false
                self.cexpr = e6
                self.ck = 2
                return self.at_end()
        return false

    def tokenize(var self, line: str):
        """Split a line into tokens, "@" standing for a bad one.

        line: the source line.
        """
        self.toks.clear()
        var text = line
        h = text.find("#")
        if h >= 0:
            text = text.byte_slice(0, h)
        n = len(text)
        var i = 0
        while i < n:
            c = text[i]
            if c == ' ':
                i += 1
            elif is_wordc(c):
                var j = i
                while j < n and is_wordc(text[j]):
                    j += 1
                w = text.slice(i, j)
                i = j
                if is_digit(w[0]):
                    var alld = true
                    for d in w:
                        if not is_digit(d):
                            alld = false
                    if alld:
                        self.toks.append(w)
                    else:
                        self.toks.append("@")
                else:
                    self.toks.append(w)
            else:
                var two = ""
                if i + 1 < n:
                    two = text.slice(i, i + 2)
                if two in ["==", "!=", "<=", ">="]:
                    self.toks.append(two)
                    i += 2
                else:
                    s1 = str(c)
                    if s1 in ["<", ">", "=", "+", "-", "*", "/", "%", "(", ")", ","]:
                        self.toks.append(s1)
                    else:
                        self.toks.append("@")
                    i += 1

    def load(var self, text: str) -> bool:
        """Parse and check the whole program.

        text: the source.
        returns: true when there is no static error.
        """
        lines = text.split("\n")
        var stack: list[int] = []
        for ln in range(len(lines)):
            self.tokenize(lines[ln])
            if len(self.toks) == 0:
                continue
            lineno = ln + 1
            self.pos = 0
            self.bad = false
            ok = self.parse_stmt()
            if not ok:
                print(f"line {lineno}: syntax error")
                return false
            kind = self.ck
            s = len(self.sk)
            var top = -1
            if len(stack) > 0:
                top = stack[len(stack) - 1]
            if kind == 8:
                if len(stack) > 0:
                    print(f"line {lineno}: nested func")
                    return false
                fnm = self.cname
                if self.funcs.contains(fnm):
                    print(f"line {lineno}: duplicate func {fnm}")
                    return false
                np = len(self.cparams)
                for pi in range(np):
                    for pj in range(pi):
                        if self.cparams[pi] == self.cparams[pj]:
                            dn = self.cparams[pi]
                            print(f"line {lineno}: duplicate parameter {dn}")
                            return false
            if kind == 9:
                if len(stack) == 0 or self.sk[stack[0]] != 8:
                    print(f"line {lineno}: return outside func")
                    return false
            if kind == 5:
                if top < 0 or self.sk[top] != 4 or self.hadelse[top]:
                    print(f"line {lineno}: unexpected else")
                    return false
            if kind == 6:
                if top < 0:
                    print(f"line {lineno}: unexpected end")
                    return false
            self.sk.append(kind)
            self.sname.append(self.cname)
            self.sexpr.append(self.cexpr)
            self.sargs.append(self.cargs.clone())
            self.sparams.append(self.cparams.clone())
            self.sline.append(lineno)
            self.jmp.append(-1)
            self.hadelse.append(false)
            self.elsei.append(-1)
            if kind == 4 or kind == 7:
                stack.append(s)
            elif kind == 8:
                self.funcs.set(self.cname, s)
                stack.append(s)
            elif kind == 5:
                self.hadelse[top] = true
                self.jmp[top] = s + 1
                self.elsei[top] = s
            elif kind == 6:
                stack.pop()
                if self.sk[top] == 7:
                    self.jmp[top] = s
                    self.jmp[s] = top
                elif self.sk[top] == 4:
                    if self.hadelse[top]:
                        ei = self.elsei[top]
                        self.jmp[ei] = s
                    else:
                        self.jmp[top] = s
                else:
                    self.jmp[top] = s
        if len(stack) > 0:
            tp = stack[len(stack) - 1]
            print(f"line {self.sline[tp]}: missing end")
            return false
        return true

    def fail(var self, msg: str):
        """Record a runtime error, the first one only.

        msg: the message.
        """
        if self.err == "":
            self.err = msg
            self.errline = self.curline

    def ev(var self, n: int) -> int:
        """Evaluate an expression node.

        n: the node index.
        returns: its value (0 after an error).
        """
        if self.err != "":
            return 0
        k = self.ak[n]
        if k == 0:
            return self.an[n]
        if k == 1:
            vn = self.asn[n]
            key = f"{self.cur}:{vn}"
            o = self.vars.get(key)
            if o.is_some():
                return o.unwrap()
            self.fail(f"undefined variable {vn}")
            return 0
        if k == 3:
            c3 = self.akids[n][0]
            v3 = self.ev(c3)
            return -v3
        if k == 4:
            c4 = self.akids[n][0]
            v4 = self.ev(c4)
            if v4 == 0:
                return 1
            return 0
        if k == 5:
            ca = self.akids[n][0]
            cb = self.akids[n][1]
            l = self.ev(ca)
            if self.err != "":
                return 0
            r = self.ev(cb)
            if self.err != "":
                return 0
            op = self.an[n]
            if op == 0:
                return l + r
            if op == 1:
                return l - r
            if op == 2:
                return l * r
            if op == 3 or op == 4:
                if r == 0:
                    self.fail("division by zero")
                    return 0
                if op == 3:
                    return l / r
                return l % r
            var res = false
            if op == 5:
                res = l == r
            elif op == 6:
                res = l != r
            elif op == 7:
                res = l < r
            elif op == 8:
                res = l <= r
            elif op == 9:
                res = l > r
            else:
                res = l >= r
            if res:
                return 1
            return 0
        if k == 6:
            c6a = self.akids[n][0]
            c6b = self.akids[n][1]
            l6 = self.ev(c6a)
            if self.err != "":
                return 0
            if l6 == 0:
                return 0
            r6 = self.ev(c6b)
            if self.err != "":
                return 0
            if r6 != 0:
                return 1
            return 0
        if k == 7:
            c7a = self.akids[n][0]
            c7b = self.akids[n][1]
            l7 = self.ev(c7a)
            if self.err != "":
                return 0
            if l7 != 0:
                return 1
            r7 = self.ev(c7b)
            if self.err != "":
                return 0
            if r7 != 0:
                return 1
            return 0
        if k == 2:
            name = self.asn[n]
            fo = self.funcs.get(name)
            if fo.is_none():
                self.fail(f"undefined function {name}")
                return 0
            f = fo.unwrap()
            nargs = len(self.akids[n])
            if nargs != len(self.sparams[f]):
                self.fail(f"wrong number of arguments for {name}")
                return 0
            var vals: list[int] = []
            for ai in range(nargs):
                ae = self.akids[n][ai]
                av = self.ev(ae)
                if self.err != "":
                    return 0
                vals.append(av)
            if self.depth >= 50:
                self.fail("stack overflow")
                return 0
            savedc = self.cur
            savedl = self.curline
            self.nframes += 1
            self.cur = self.nframes
            self.depth += 1
            for bi in range(nargs):
                pn = self.sparams[f][bi]
                bv = vals[bi]
                self.vars.set(f"{self.cur}:{pn}", bv)
            stop = self.jmp[f]
            self.run(f + 1, stop)
            self.depth -= 1
            self.cur = savedc
            self.curline = savedl
            if self.returning:
                self.returning = false
                return self.retval
            return 0
        return 0

    def run(var self, start: int, stop: int):
        """Run statements from start up to stop.

        start: the first statement index.
        stop: the index to stop before.
        """
        var pc = start
        while pc < stop and self.err == "" and not self.returning:
            self.curline = self.sline[pc]
            k = self.sk[pc]
            var nxt = pc + 1
            if k == 0:
                e0 = self.sexpr[pc]
                v0 = self.ev(e0)
                if self.err == "":
                    nm0 = self.sname[pc]
                    self.vars.set(f"{self.cur}:{nm0}", v0)
            elif k == 1:
                e1 = self.sexpr[pc]
                v1 = self.ev(e1)
                if self.err == "":
                    nm1 = self.sname[pc]
                    key1 = f"{self.cur}:{nm1}"
                    if self.vars.contains(key1):
                        self.vars.set(key1, v1)
                    else:
                        self.fail(f"undefined variable {nm1}")
            elif k == 2:
                e2 = self.sexpr[pc]
                self.ev(e2)
            elif k == 3:
                var parts: list[str] = []
                cnt = len(self.sargs[pc])
                for i in range(cnt):
                    ae = self.sargs[pc][i]
                    pv = self.ev(ae)
                    if self.err != "":
                        break
                    parts.append(f"{pv}")
                if self.err == "":
                    print(" ".join(parts))
            elif k == 4:
                e4 = self.sexpr[pc]
                v4 = self.ev(e4)
                if self.err == "" and v4 == 0:
                    nxt = self.jmp[pc]
            elif k == 5:
                nxt = self.jmp[pc]
            elif k == 6:
                j6 = self.jmp[pc]
                if j6 >= 0:
                    nxt = j6
            elif k == 7:
                e7 = self.sexpr[pc]
                v7 = self.ev(e7)
                if self.err == "" and v7 == 0:
                    nxt = self.jmp[pc] + 1
            elif k == 8:
                nxt = self.jmp[pc] + 1
            elif k == 9:
                e9 = self.sexpr[pc]
                v9 = self.ev(e9)
                if self.err == "":
                    self.retval = v9
                    self.returning = true
            pc = nxt


def main() -> int:
    """Read a program from stdin, check it and run it.

    returns: the exit status.
    """
    var g = gz_open("/dev/stdin", "r").unwrap()
    text = g.read().unwrap_or("")
    var m = M()
    if not m.load(text):
        return 2
    total = len(m.sk)
    m.run(0, total)
    if m.err != "":
        print(f"line {m.errline}: {m.err}")
        return 1
    return 0
```