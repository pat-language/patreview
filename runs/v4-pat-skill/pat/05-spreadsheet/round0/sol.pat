"""Spreadsheet with integer formulas."""

NCELL = 2574

def is_digit(c: char) -> bool:
    """Digit test.

    c: the char.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def is_upper(c: char) -> bool:
    """Uppercase test.

    c: the char.
    returns: true for A-Z.
    """
    return c >= 'A' and c <= 'Z'

def is_alpha(c: char) -> bool:
    """Letter test.

    c: the char.
    returns: true for a letter.
    """
    return is_upper(c) or (c >= 'a' and c <= 'z')

def tokenize(s: str) -> list[str]:
    """Split a formula into tokens.

    s: the formula text.
    returns: tokens, or a single "?" when unparsable.
    """
    var out: list[str] = []
    var i = 0
    let_n = len(s)
    while i < let_n:
        c = s[i]
        if c == ' ':
            i += 1
        elif is_digit(c):
            var j = i + 1
            while j < let_n and is_digit(s[j]):
                j += 1
            out.append(s[i:j])
            i = j
        elif is_alpha(c):
            var j = i + 1
            while j < let_n and (is_alpha(s[j]) or is_digit(s[j])):
                j += 1
            out.append(s[i:j])
            i = j
        elif c == '+' or c == '-' or c == '*' or c == '/' or c == '(' or c == ')' or c == ',' or c == ':':
            out.append(str(c))
            i += 1
        else:
            return ["?"]
    return out

def refpat(t: str) -> bool:
    """Is the word letters followed by digits.

    t: the word.
    returns: true for uppercase letters then digits.
    """
    var i = 0
    n = len(t)
    while i < n and is_upper(t[i]):
        i += 1
    if i == 0 or i == n:
        return false
    while i < n:
        if not is_digit(t[i]):
            return false
        i += 1
    return true

def cellid(t: str) -> int:
    """Cell index of a name.

    t: the word.
    returns: row-major index, or -1 when not a cell name.
    """
    n = len(t)
    if n < 2 or n > 3 or not is_upper(t[0]) or not is_digit(t[1]) or t[1] == '0':
        return -1
    var row = int(t[1]) - 48
    if n == 3:
        if not is_digit(t[2]):
            return -1
        row = row * 10 + int(t[2]) - 48
    return (row - 1) * 26 + (int(t[0]) - 65)

class Sheet:
    """The sheet and parser state.

    tk: tokens per cell.
    ne: non-empty flags.
    st: static status 0 ok, 1 parse, 2 ref.
    deps: dependencies.
    val: values.
    er: error codes.
    state: dfs state.
    cid: current cell.
    pos: token position.
    ev: evaluating flag.
    fail: parse failed.
    bad: invalid ref seen.
    e: error of last expr.
    cd: collected deps.
    """
    tk: list[list[str]]
    ne: list[bool]
    st: list[int]
    deps: list[list[int]]
    val: list[int]
    er: list[int]
    state: list[int]
    cid: int
    pos: int
    ev: bool
    fail: bool
    bad: bool
    e: int
    cd: list[int]

    def at(self, k: int) -> str:
        """Token at offset from the position.

        k: offset.
        returns: the token or empty text.
        """
        t = self.tk[self.cid]
        if self.pos + k < len(t):
            return t[self.pos + k]
        return ""

    def expr(var self) -> int:
        """Parse an expression.

        returns: its value.
        """
        var v = self.term()
        var e = self.e
        while not self.fail:
            t = self.at(0)
            if t == "+" or t == "-":
                self.pos += 1
                r = self.term()
                re = self.e
                if e == 0:
                    if re != 0:
                        e = re
                    elif t == "+":
                        v = v + r
                    else:
                        v = v - r
            else:
                break
        self.e = e
        return v

    def term(var self) -> int:
        """Parse a term.

        returns: its value.
        """
        var v = self.unary()
        var e = self.e
        while not self.fail:
            t = self.at(0)
            if t == "*" or t == "/":
                self.pos += 1
                r = self.unary()
                re = self.e
                if e == 0:
                    if re != 0:
                        e = re
                    elif t == "*":
                        v = v * r
                    elif r == 0:
                        e = 4
                    else:
                        v = v / r
            else:
                break
        self.e = e
        return v

    def unary(var self) -> int:
        """Parse a unary expression.

        returns: its value.
        """
        if self.at(0) == "-":
            self.pos += 1
            v = self.unary()
            if self.e == 0:
                return -v
            return 0
        return self.primary()

    def primary(var self) -> int:
        """Parse a primary.

        returns: its value.
        """
        self.e = 0
        t = self.at(0)
        if t == "":
            self.fail = true
            return 0
        c = t[0]
        if is_digit(c):
            self.pos += 1
            return t.parse_int().unwrap_or(0)
        if t == "(":
            self.pos += 1
            v = self.expr()
            if self.fail:
                return 0
            if self.at(0) != ")":
                self.fail = true
                return 0
            self.pos += 1
            return v
        if is_alpha(c):
            self.pos += 1
            if self.at(0) == "(":
                if t == "SUM" or t == "MIN" or t == "MAX" or t == "COUNT":
                    self.pos += 1
                    return self.call(t)
                self.fail = true
                return 0
            if not refpat(t):
                self.fail = true
                return 0
            id = cellid(t)
            if id < 0:
                self.bad = true
                return 0
            if self.ev:
                if self.ne[id]:
                    self.e = self.er[id]
                    return self.val[id]
            else:
                self.cd.append(id)
            return 0
        self.fail = true
        return 0

    def call(var self, name: str) -> int:
        """Parse and evaluate a function call after its parenthesis.

        name: the function name.
        returns: its value.
        """
        var items: list[int] = []
        var ferr = 0
        while true:
            t = self.at(0)
            if is_alpha(t[0] if t != "" else '?') and self.at(1) == ":":
                t2 = self.at(2)
                if not refpat(t) or not refpat(t2):
                    self.fail = true
                    return 0
                self.pos += 3
                a = cellid(t)
                b = cellid(t2)
                if a < 0 or b < 0:
                    self.bad = true
                else:
                    r1 = min(a / 26, b / 26)
                    r2 = max(a / 26, b / 26)
                    c1 = min(a % 26, b % 26)
                    c2 = max(a % 26, b % 26)
                    for r in range(r1, r2 + 1):
                        for c in range(c1, c2 + 1):
                            id = r * 26 + c
                            if self.ev:
                                if self.ne[id]:
                                    if self.er[id] != 0:
                                        if ferr == 0:
                                            ferr = self.er[id]
                                    else:
                                        items.append(self.val[id])
                            else:
                                self.cd.append(id)
            else:
                v = self.expr()
                if self.fail:
                    return 0
                if self.e != 0:
                    if ferr == 0:
                        ferr = self.e
                else:
                    items.append(v)
            nt = self.at(0)
            if nt == ",":
                self.pos += 1
            elif nt == ")":
                self.pos += 1
                break
            else:
                self.fail = true
                return 0
        self.e = ferr
        if ferr != 0 or len(items) == 0:
            if name == "COUNT":
                return 0
            return 0
        if name == "COUNT":
            return len(items)
        var r = items[0]
        for x in items:
            if name == "SUM":
                pass
            elif name == "MIN":
                r = min(r, x)
            else:
                r = max(r, x)
        if name == "SUM":
            r = 0
            for x in items:
                r += x
        return r

    def check(var self, id: int):
        """Parse a cell's formula for syntax, refs and dependencies.

        id: the cell.
        """
        self.cid = id
        self.pos = 0
        self.ev = false
        self.fail = false
        self.bad = false
        self.cd.clear()
        self.expr()
        if not self.fail and self.pos != len(self.tk[id]):
            self.fail = true
        if self.fail:
            self.st[id] = 1
            self.deps[id] = []
        elif self.bad:
            self.st[id] = 2
            self.deps[id] = []
        else:
            self.st[id] = 0
            self.deps[id] = self.cd.clone()

    def resolve(var self, id: int):
        """Compute a cell's value, resolving dependencies first.

        id: the cell.
        """
        self.state[id] = 1
        self.val[id] = 0
        self.er[id] = 0
        if not self.ne[id]:
            self.state[id] = 2
            return
        if self.st[id] != 0:
            self.er[id] = self.st[id]
            self.state[id] = 2
            return
        var cyc = false
        ds = self.deps[id].clone()
        for d in ds:
            if self.state[d] == 1:
                cyc = true
            else:
                if self.state[d] == 0:
                    self.resolve(d)
                if self.er[d] == 3:
                    cyc = true
        if cyc:
            self.er[id] = 3
            self.state[id] = 2
            return
        self.cid = id
        self.pos = 0
        self.ev = true
        self.fail = false
        self.bad = false
        v = self.expr()
        self.val[id] = v
        self.er[id] = self.e
        self.state[id] = 2

    def show(self, id: int) -> str:
        """Render a resolved value.

        id: the cell.
        returns: text.
        """
        e = self.er[id]
        if e == 1:
            return "#PARSE"
        if e == 2:
            return "#REF"
        if e == 3:
            return "#CYCLE"
        if e == 4:
            return "#DIV0"
        return str(self.val[id])

    def reset(var self):
        """Clear the dfs state."""
        for i in range(NCELL):
            self.state[i] = 0

def name_of(id: int) -> str:
    """Cell name of an index.

    id: the index.
    returns: like A1.
    """
    return str(char(65 + id % 26)) + str(id / 26 + 1)

def main():
    """Run the spreadsheet."""
    lines = open("/dev/stdin", "r").unwrap().lines().unwrap()
    var sh = Sheet([[] for _ in range(NCELL)], [false for _ in range(NCELL)], [0 for _ in range(NCELL)], [[] for _ in range(NCELL)], [0 for _ in range(NCELL)], [0 for _ in range(NCELL)], [0 for _ in range(NCELL)], 0, 0, false, false, false, 0, [])
    var bad = false
    for ln, line in enumerate(lines, 1):
        n = len(line)
        var i = 0
        while i < n and line[i] == ' ':
            i += 1
        if i == n:
            continue
        var isset = false
        var id = -1
        if is_upper(line[i]):
            var j = i + 1
            while j < n and is_digit(line[j]):
                j += 1
            id = cellid(line[i:j])
            if id >= 0:
                while j < n and line[j] == ' ':
                    j += 1
                if j < n and line[j] == '=':
                    isset = true
                    sh.tk[id] = tokenize(line[j + 1:])
                    sh.ne[id] = true
                    sh.check(id)
        if isset:
            continue
        toks = [w for w in line.split(" ") if w != ""]
        var ok = false
        if len(toks) == 2:
            cid = cellid(toks[1])
            if cid >= 0:
                if toks[0] == "clear":
                    ok = true
                    sh.ne[cid] = false
                    sh.tk[cid] = []
                    sh.deps[cid] = []
                elif toks[0] == "print":
                    ok = true
                    if not sh.ne[cid]:
                        print(f"{toks[1]} empty")
                    else:
                        sh.reset()
                        sh.resolve(cid)
                        print(f"{toks[1]} {sh.show(cid)}")
        if not ok:
            bad = true
            print(f"line {ln}: bad command")
    print("---")
    sh.reset()
    for k in range(NCELL):
        if sh.ne[k] and sh.state[k] == 0:
            sh.resolve(k)
    for k in range(NCELL):
        if sh.ne[k]:
            print(f"{name_of(k)} {sh.show(k)}")
    if bad:
        exit(1)
