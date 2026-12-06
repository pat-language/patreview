The error was in `Parser.arg`: `b = ""` was a plain binding that I reassigned later. It is now `var b = ""`. Nothing else changed.

```pat
"""Spreadsheet with integer formulas, evaluated on demand."""

NCELLS = 2574

@copy
class Val:
    """An integer or an error.

    err: 0 for an integer, 1 PARSE, 2 REF, 3 CYCLE, 4 DIV0.
    n: the integer value.
    """
    err: int
    n: int

def is_digit(c: char) -> bool:
    """Tell whether a char is a digit.

    c: the char.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def is_upper(c: char) -> bool:
    """Tell whether a char is an uppercase letter.

    c: the char.
    returns: true for A-Z.
    """
    return c >= 'A' and c <= 'Z'

def is_alpha(c: char) -> bool:
    """Tell whether a char is a letter.

    c: the char.
    returns: true for a-z and A-Z.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z')

def cell_index(w: str) -> int:
    """Index of a cell name.

    w: the text.
    returns: row-major index, or -1 if not a cell name.
    """
    n = len(w)
    if n < 2 or n > 3:
        return -1
    if not is_upper(w[0]):
        return -1
    if w[1] == '0':
        return -1
    var row = 0
    for i in range(1, n):
        c = w[i]
        if not is_digit(c):
            return -1
        row = row * 10 + (int(c) - 48)
    if row < 1 or row > 99:
        return -1
    return (row - 1) * 26 + (int(w[0]) - 65)

def cell_name(i: int) -> str:
    """Name of a cell index.

    i: the index.
    returns: the name such as A1.
    """
    col = char(65 + i % 26)
    row = i / 26 + 1
    return f"{col}{row}"

def ref_shape(w: str) -> bool:
    """Tell whether a word is uppercase letters then digits.

    w: the word.
    returns: true if it has that shape.
    """
    n = len(w)
    var i = 0
    while i < n and is_upper(w[i]):
        i += 1
    if i == 0 or i == n:
        return false
    while i < n:
        if not is_digit(w[i]):
            return false
        i += 1
    return true

def tokenize(s: str) -> list[str]:
    """Split a formula text into tokens; "?" marks a bad character.

    s: the text.
    returns: the tokens.
    """
    var out: list[str] = []
    var i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == ' ':
            i += 1
        elif is_digit(c):
            var j = i
            while j < n and is_digit(s[j]):
                j += 1
            out.append(s[i:j])
            i = j
        elif is_alpha(c):
            var j = i
            while j < n and (is_alpha(s[j]) or is_digit(s[j])):
                j += 1
            out.append(s[i:j])
            i = j
        elif c == '+' or c == '-' or c == '*' or c == '/' or c == '(' or c == ')' or c == ',' or c == ':':
            out.append(str(c))
            i += 1
        else:
            out.append("?")
            return out
    return out

class Parser:
    """Checks a formula and collects its references.

    toks: the tokens.
    pos: the current position.
    bad: an invalid reference was seen.
    deps: the cells depended on.
    """
    toks: list[str]
    pos: int
    bad: bool
    deps: list[int]

    def peek(self) -> str:
        """Current token.

        returns: the token or an empty string at the end.
        """
        if self.pos < len(self.toks):
            return self.toks[self.pos]
        return ""

    def expr(var self) -> bool:
        """Parse an expression.

        returns: true on success.
        """
        if not self.term():
            return false
        while self.peek() == "+" or self.peek() == "-":
            self.pos += 1
            if not self.term():
                return false
        return true

    def term(var self) -> bool:
        """Parse a term.

        returns: true on success.
        """
        if not self.unary():
            return false
        while self.peek() == "*" or self.peek() == "/":
            self.pos += 1
            if not self.unary():
                return false
        return true

    def unary(var self) -> bool:
        """Parse a unary expression.

        returns: true on success.
        """
        if self.peek() == "-":
            self.pos += 1
            return self.unary()
        return self.primary()

    def primary(var self) -> bool:
        """Parse a primary.

        returns: true on success.
        """
        t = self.peek()
        if t == "":
            return false
        if t == "(":
            self.pos += 1
            if not self.expr():
                return false
            if self.peek() != ")":
                return false
            self.pos += 1
            return true
        c = t[0]
        if is_digit(c):
            self.pos += 1
            return true
        if is_alpha(c):
            self.pos += 1
            if self.peek() == "(":
                return self.call(t)
            if not ref_shape(t):
                return false
            i = cell_index(t)
            if i < 0:
                self.bad = true
            else:
                self.deps.append(i)
            return true
        return false

    def call(var self, name: str) -> bool:
        """Parse a function call after its name.

        name: the function name.
        returns: true on success.
        """
        if not (name == "SUM" or name == "MIN" or name == "MAX" or name == "COUNT"):
            return false
        self.pos += 1
        while true:
            if not self.arg():
                return false
            sep = self.peek()
            if sep == ",":
                self.pos += 1
            elif sep == ")":
                self.pos += 1
                return true
            else:
                return false
        return false

    def arg(var self) -> bool:
        """Parse a function argument.

        returns: true on success.
        """
        a = self.peek()
        if a != "" and ref_shape(a) and self.pos + 1 < len(self.toks) and self.toks[self.pos + 1] == ":":
            var b = ""
            if self.pos + 2 < len(self.toks):
                b = self.toks[self.pos + 2]
            if not ref_shape(b):
                return false
            self.pos += 3
            i1 = cell_index(a)
            i2 = cell_index(b)
            if i1 < 0 or i2 < 0:
                self.bad = true
                return true
            r1 = i1 / 26
            r2 = i2 / 26
            c1 = i1 % 26
            c2 = i2 % 26
            for r in range(min(r1, r2), max(r1, r2) + 1):
                for c in range(min(c1, c2), max(c1, c2) + 1):
                    self.deps.append(r * 26 + c)
            return true
        return self.expr()

def combine(op: str, a: Val, b: Val) -> Val:
    """Apply a binary operator with error propagation.

    op: the operator.
    a: the left value.
    b: the right value.
    returns: the result.
    """
    if a.err != 0:
        return a
    if b.err != 0:
        return b
    if op == "+":
        return Val(0, a.n + b.n)
    if op == "-":
        return Val(0, a.n - b.n)
    if op == "*":
        return Val(0, a.n * b.n)
    if b.n == 0:
        return Val(4, 0)
    return Val(0, a.n / b.n)

def fmt_val(v: Val) -> str:
    """Format a value.

    v: the value.
    returns: its text.
    """
    if v.err == 0:
        return str(v.n)
    if v.err == 1:
        return "#PARSE"
    if v.err == 2:
        return "#REF"
    if v.err == 3:
        return "#CYCLE"
    return "#DIV0"

def dfs(i: int, deps: list[list[int]], state: var list[int], cyc: var list[bool]) -> bool:
    """Depth-first search marking cells that reach a cycle.

    i: the cell.
    deps: dependencies of every cell.
    state: 0 new, 1 on stack, 2 done.
    cyc: cyclic flags.
    returns: whether the cell is cyclic.
    """
    state[i] = 1
    var res = false
    for d in deps[i]:
        if state[d] == 1:
            res = true
        elif state[d] == 0:
            if dfs(d, deps, state, cyc):
                res = true
        elif cyc[d]:
            res = true
    state[i] = 2
    cyc[i] = res
    return res

class Sheet:
    """The spreadsheet.

    toks: formula tokens per cell.
    status: 0 empty, 1 parse error, 2 ref error, 3 valid.
    deps: dependencies per cell.
    cyc: cyclic flags.
    vals: memoized values.
    vdone: memo flags.
    dirty: the cyclic flags are stale.
    """
    toks: list[list[str]]
    status: list[int]
    deps: list[list[int]]
    cyc: list[bool]
    vals: list[Val]
    vdone: list[bool]
    dirty: bool

    def set_cell(var self, i: int, text: str):
        """Put a formula in a cell.

        i: the cell.
        text: the formula text.
        """
        toks = tokenize(text)
        var d: list[int] = []
        var p = Parser(toks.clone(), 0, false, move d)
        var ok = p.expr()
        if ok and p.pos != len(p.toks):
            ok = false
        if not ok:
            self.status[i] = 1
            var e: list[int] = []
            self.deps[i] = move e
        elif p.bad:
            self.status[i] = 2
            var e: list[int] = []
            self.deps[i] = move e
        else:
            self.status[i] = 3
            self.deps[i] = p.deps.clone()
        self.toks[i] = move toks
        self.dirty = true

    def clear_cell(var self, i: int):
        """Empty a cell.

        i: the cell.
        """
        self.status[i] = 0
        var e: list[int] = []
        self.deps[i] = move e
        var t: list[str] = []
        self.toks[i] = move t
        self.dirty = true

    def refresh(var self):
        """Recompute cyclic flags and reset the memo."""
        var state = [0 for _ in range(NCELLS)]
        var cyc = [false for _ in range(NCELLS)]
        for i in range(NCELLS):
            if state[i] == 0:
                dfs(i, self.deps, state, cyc)
        self.cyc = move cyc
        self.vdone = [false for _ in range(NCELLS)]
        self.dirty = false

    def value(var self, i: int) -> Val:
        """Value of a cell.

        i: the cell.
        returns: its value (0 if empty).
        """
        if self.vdone[i]:
            return self.vals[i]
        var r = Val(0, 0)
        s = self.status[i]
        if s == 1:
            r = Val(1, 0)
        elif s == 2:
            r = Val(2, 0)
        elif s == 3:
            if self.cyc[i]:
                r = Val(3, 0)
            else:
                toks = self.toks[i].clone()
                var pos: list[int] = [0]
                r = self.e_expr(toks, pos)
        self.vals[i] = r
        self.vdone[i] = true
        return r

    def e_expr(var self, toks: list[str], pos: var list[int]) -> Val:
        """Evaluate an expression.

        toks: the tokens.
        pos: the position.
        returns: the value.
        """
        var l = self.e_term(toks, pos)
        while pos[0] < len(toks) and (toks[pos[0]] == "+" or toks[pos[0]] == "-"):
            op = toks[pos[0]]
            pos[0] += 1
            r = self.e_term(toks, pos)
            l = combine(op, l, r)
        return l

    def e_term(var self, toks: list[str], pos: var list[int]) -> Val:
        """Evaluate a term.

        toks: the tokens.
        pos: the position.
        returns: the value.
        """
        var l = self.e_unary(toks, pos)
        while pos[0] < len(toks) and (toks[pos[0]] == "*" or toks[pos[0]] == "/"):
            op = toks[pos[0]]
            pos[0] += 1
            r = self.e_unary(toks, pos)
            l = combine(op, l, r)
        return l

    def e_unary(var self, toks: list[str], pos: var list[int]) -> Val:
        """Evaluate a unary expression.

        toks: the tokens.
        pos: the position.
        returns: the value.
        """
        if toks[pos[0]] == "-":
            pos[0] += 1
            v = self.e_unary(toks, pos)
            if v.err != 0:
                return v
            return Val(0, -v.n)
        return self.e_primary(toks, pos)

    def e_primary(var self, toks: list[str], pos: var list[int]) -> Val:
        """Evaluate a primary.

        toks: the tokens.
        pos: the position.
        returns: the value.
        """
        t = toks[pos[0]]
        pos[0] += 1
        if t == "(":
            v = self.e_expr(toks, pos)
            pos[0] += 1
            return v
        if is_digit(t[0]):
            return Val(0, t.parse_int().unwrap())
        if pos[0] < len(toks) and toks[pos[0]] == "(":
            return self.e_call(t, toks, pos)
        idx = cell_index(t)
        return self.value(idx)

    def e_call(var self, name: str, toks: list[str], pos: var list[int]) -> Val:
        """Evaluate a function call.

        name: the function.
        toks: the tokens.
        pos: the position, at the opening parenthesis.
        returns: the value.
        """
        pos[0] += 1
        var items: list[Val] = []
        while true:
            a = toks[pos[0]]
            if pos[0] + 1 < len(toks) and toks[pos[0] + 1] == ":":
                b = toks[pos[0] + 2]
                pos[0] += 3
                i1 = cell_index(a)
                i2 = cell_index(b)
                r1 = i1 / 26
                r2 = i2 / 26
                c1 = i1 % 26
                c2 = i2 % 26
                for r in range(min(r1, r2), max(r1, r2) + 1):
                    for c in range(min(c1, c2), max(c1, c2) + 1):
                        k = r * 26 + c
                        if self.status[k] != 0:
                            items.append(self.value(k))
            else:
                items.append(self.e_expr(toks, pos))
            sep = toks[pos[0]]
            pos[0] += 1
            if sep == ")":
                break
        for it in items:
            if it.err != 0:
                return it
        if name == "COUNT":
            return Val(0, len(items))
        if len(items) == 0:
            return Val(0, 0)
        if name == "SUM":
            var s = 0
            for it in items:
                s += it.n
            return Val(0, s)
        var acc = items[0].n
        for it in items:
            if name == "MIN":
                if it.n < acc:
                    acc = it.n
            else:
                if it.n > acc:
                    acc = it.n
        return Val(0, acc)

    def query(var self, i: int) -> str:
        """Printable value of a cell.

        i: the cell.
        returns: the text, or empty.
        """
        if self.dirty:
            self.refresh()
        if self.status[i] == 0:
            return "empty"
        v = self.value(i)
        return fmt_val(v)

def make_sheet() -> Sheet:
    """Build an empty sheet.

    returns: the sheet.
    """
    var toks: list[list[str]] = []
    var deps: list[list[int]] = []
    for _ in range(NCELLS):
        var a: list[str] = []
        toks.append(move a)
        var b: list[int] = []
        deps.append(move b)
    var status = [0 for _ in range(NCELLS)]
    var cyc = [false for _ in range(NCELLS)]
    var vals = [Val(0, 0) for _ in range(NCELLS)]
    var vdone = [false for _ in range(NCELLS)]
    return Sheet(move toks, move status, move deps, move cyc, move vals, move vdone, true)

def set_target(line: str) -> (int, int):
    """Detect a set line.

    line: the line.
    returns: the cell index and the position of the equals sign, or (-1, 0).
    """
    n = len(line)
    var i = 0
    while i < n and line[i] == ' ':
        i += 1
    if i >= n or not is_upper(line[i]):
        return (-1, 0)
    var j = i + 1
    while j < n and is_digit(line[j]):
        j += 1
    idx = cell_index(line[i:j])
    if idx < 0:
        return (-1, 0)
    var k = j
    while k < n and line[k] == ' ':
        k += 1
    if k >= n or line[k] != '=':
        return (-1, 0)
    return (idx, k)

def main() throws IoError:
    """Run the spreadsheet commands from stdin.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var sh = make_sheet()
    var bad = false
    for n, line in enumerate(lines, 1):
        t = set_target(line)
        if t[0] >= 0:
            sh.set_cell(t[0], line[t[1] + 1:])
            continue
        parts = [w for w in line.split(" ") if w != ""]
        if len(parts) == 0:
            continue
        var done = false
        if len(parts) == 2 and cell_index(parts[1]) >= 0:
            cmd = parts[0]
            ci = cell_index(parts[1])
            if cmd == "clear":
                sh.clear_cell(ci)
                done = true
            elif cmd == "print":
                res = sh.query(ci)
                nm = cell_name(ci)
                print(f"{nm} {res}")
                done = true
        if not done:
            print(f"line {n}: bad command")
            bad = true
    print("---")
    for i in range(NCELLS):
        if sh.status[i] != 0:
            res = sh.query(i)
            nm = cell_name(i)
            print(f"{nm} {res}")
    if bad:
        exit(1)
```