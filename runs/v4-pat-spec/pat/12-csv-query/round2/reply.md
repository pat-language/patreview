The error is in `Q.parse`. The `self.problem(self.dpos[i], ...)` call reads `self` in its arguments while the call borrows `self` mutably. I now read the token index and build the message into locals before the call. Nothing else changed.

```pat
"""Queries on a CSV table."""

from std.fs import read_file


class QErr:
    """A query or table error.

    msg: the text after `error: `.
    """
    msg: str

    @trait(Error)
    def message(self) -> str:
        """The message.

        returns: the error text.
        """
        return self.msg


class Tok:
    """A query token.

    kind: 0 column word, 1 keyword, 2 integer, 3 string, 4 symbol.
    text: the token as written.
    up: the uppercase keyword, or the decoded value of a string.
    """
    kind: int
    text: str
    up: str


class Item:
    """A select item or an order key.

    kind: 0 column, 1 COUNT, 2 SUM, 3 MIN, 4 MAX, 5 AVG.
    col: the column index, -1 for COUNT(*).
    name: the header name.
    desc: descending order (keys only).
    """
    kind: int
    col: int
    name: str
    desc: bool = false


class Node:
    """A condition node.

    kind: 0 or, 1 and, 2 not, 3 comparison.
    a: first child.
    b: second child.
    op: the comparison symbol.
    lk: left operand kind (0 column, 1 integer, 2 string).
    lv: left column index or integer.
    ls: left string.
    rk: right operand kind.
    rv: right column index or integer.
    rs: right string.
    """
    kind: int
    a: int
    b: int
    op: str
    lk: int
    lv: int
    ls: str
    rk: int
    rv: int
    rs: str


class Opd:
    """A parsed operand.

    kind: 0 column, 1 integer, 2 string.
    v: column index or integer value.
    s: string value.
    t: type, 0 integer, 1 text, -1 unknown.
    """
    kind: int
    v: int
    s: str
    t: int


class Val:
    """A result value.

    kind: 0 integer, 1 text, 2 null, 3 average.
    n: the integer or the numerator.
    s: the text.
    d: the denominator.
    """
    kind: int
    n: int
    s: str
    d: int


class Table:
    """The table.

    names: column names.
    isint: whether each column is integer.
    raw: the rows as text.
    nums: the rows as integers (0 in text columns).
    """
    names: list[str]
    isint: list[bool]
    raw: list[list[str]]
    nums: list[list[int]]


class Q:
    """A query being parsed.

    names: the table's column names.
    isint: the table's column types.
    toks: the tokens.
    pos: the index of the current token.
    items: the select items.
    keys: the order keys.
    nodes: the condition nodes.
    root: the index of the condition's root node, -1 when there is none.
    gcol: the GROUP BY column index, -1 when there is none.
    hasgroup: whether the query has GROUP BY.
    agg: whether an aggregate appears among the items or keys.
    limit: the LIMIT count, -1 when there is none.
    ppos: the token index of each recorded problem.
    pmsg: the message of each recorded problem.
    dpos: the token index of each directly used known column.
    dcol: the column index of each directly used known column.
    """
    names: list[str]
    isint: list[bool]
    toks: list[Tok]
    pos: int = 0
    items: list[Item] = []
    keys: list[Item] = []
    nodes: list[Node] = []
    root: int = -1
    gcol: int = -1
    hasgroup: bool = false
    agg: bool = false
    limit: int = -1
    ppos: list[int] = []
    pmsg: list[str] = []
    dpos: list[int] = []
    dcol: list[int] = []

    def ck(self) -> int:
        """Kind of the current token.

        returns: the kind, -1 at the end.
        """
        if self.pos >= len(self.toks):
            return -1
        return self.toks[self.pos].kind

    def ct(self) -> str:
        """Text of the current token.

        returns: the text, empty at the end.
        """
        if self.pos >= len(self.toks):
            return ""
        return self.toks[self.pos].text

    def cu(self) -> str:
        """Up value of the current token.

        returns: the value, empty at the end.
        """
        if self.pos >= len(self.toks):
            return ""
        return self.toks[self.pos].up

    def is_kw(self, w: str) -> bool:
        """Whether the current token is a keyword.

        w: the uppercase keyword.
        returns: true if it is.
        """
        return self.ck() == 1 and self.cu() == w

    def is_sym(self, s: str) -> bool:
        """Whether the current token is a symbol.

        s: the symbol.
        returns: true if it is.
        """
        return self.ck() == 4 and self.ct() == s

    def err_here(self) -> QErr:
        """The syntax error at the current token.

        returns: the error.
        """
        if self.pos >= len(self.toks):
            return QErr("syntax error at end")
        return QErr("syntax error at " + self.toks[self.pos].text)

    def expect_sym(var self, s: str) throws QErr:
        """Consume a symbol.

        s: the symbol.
        throws QErr: the token is not it.
        """
        if not self.is_sym(s):
            raise self.err_here()
        self.pos += 1

    def expect_kw(var self, w: str) throws QErr:
        """Consume a keyword.

        w: the keyword.
        throws QErr: the token is not it.
        """
        if not self.is_kw(w):
            raise self.err_here()
        self.pos += 1

    def problem(var self, p: int, m: str):
        """Record a semantic problem.

        p: the token index.
        m: the message.
        """
        self.ppos.append(p)
        self.pmsg.append(m)

    def parse_item(var self) -> Item throws QErr:
        """Parse an item.

        returns: the item.
        throws QErr: a syntax error.
        """
        k = self.ck()
        u = self.cu()
        if k == 0:
            tp = self.pos
            name = self.ct()
            self.pos += 1
            c = find_col(self.names, name)
            if c < 0:
                self.problem(tp, "unknown column " + name)
            else:
                self.dpos.append(tp)
                self.dcol.append(c)
            return Item(0, c, name)
        if k == 1 and (u == "COUNT" or u == "SUM" or u == "MIN" or u == "MAX" or u == "AVG"):
            fpos = self.pos
            self.pos += 1
            self.expect_sym("(")
            self.agg = true
            if u == "COUNT":
                self.expect_sym("*")
                self.expect_sym(")")
                return Item(1, -1, "COUNT(*)")
            if self.ck() != 0:
                raise self.err_here()
            name = self.ct()
            cpos = self.pos
            self.pos += 1
            self.expect_sym(")")
            c = find_col(self.names, name)
            if c < 0:
                self.problem(cpos, "unknown column " + name)
            elif (u == "SUM" or u == "AVG") and not self.isint[c]:
                self.problem(fpos, "cannot " + u + " text column " + name)
            var kind = 5
            if u == "SUM":
                kind = 2
            elif u == "MIN":
                kind = 3
            elif u == "MAX":
                kind = 4
            return Item(kind, c, u + "(" + name + ")")
        raise self.err_here()

    def parse_key(var self) throws QErr:
        """Parse an order key and store it.

        throws QErr: a syntax error.
        """
        var it = self.parse_item()
        if self.is_kw("ASC"):
            self.pos += 1
        elif self.is_kw("DESC"):
            it.desc = true
            self.pos += 1
        self.keys.append(move it)

    def parse_operand(var self) -> Opd throws QErr:
        """Parse an operand.

        returns: the operand.
        throws QErr: a syntax error.
        """
        k = self.ck()
        if k == 0:
            tp = self.pos
            name = self.ct()
            self.pos += 1
            c = find_col(self.names, name)
            if c < 0:
                self.problem(tp, "unknown column " + name)
                return Opd(0, -1, "", -1)
            if self.isint[c]:
                return Opd(0, c, "", 0)
            return Opd(0, c, "", 1)
        if k == 2:
            v = self.ct().parse_int().unwrap()
            self.pos += 1
            return Opd(1, v, "", 0)
        if k == 3:
            s = self.cu()
            self.pos += 1
            return Opd(2, 0, s, 1)
        raise self.err_here()

    def parse_neg(var self) -> int throws QErr:
        """Parse a negation level.

        returns: the node index.
        throws QErr: a syntax error.
        """
        if self.is_kw("NOT"):
            self.pos += 1
            a = self.parse_neg()
            self.nodes.append(Node(2, a, -1, "", 0, 0, "", 0, 0, ""))
            return len(self.nodes) - 1
        if self.is_sym("("):
            self.pos += 1
            a = self.parse_cond()
            self.expect_sym(")")
            return a
        left = self.parse_operand()
        cops = ["=", "!=", "<", "<=", ">", ">="]
        if self.ck() != 4 or not cops.contains(self.ct()):
            raise self.err_here()
        cpos = self.pos
        op = self.ct()
        self.pos += 1
        right = self.parse_operand()
        if left.t >= 0 and right.t >= 0 and left.t != right.t:
            self.problem(cpos, "cannot compare " + tname(left.t) + " and " + tname(right.t))
        self.nodes.append(Node(3, -1, -1, op, left.kind, left.v, left.s, right.kind, right.v, right.s))
        return len(self.nodes) - 1

    def parse_conj(var self) -> int throws QErr:
        """Parse a conjunction.

        returns: the node index.
        throws QErr: a syntax error.
        """
        var a = self.parse_neg()
        while self.is_kw("AND"):
            self.pos += 1
            b = self.parse_neg()
            self.nodes.append(Node(1, a, b, "", 0, 0, "", 0, 0, ""))
            a = len(self.nodes) - 1
        return a

    def parse_cond(var self) -> int throws QErr:
        """Parse a condition.

        returns: the node index.
        throws QErr: a syntax error.
        """
        var a = self.parse_conj()
        while self.is_kw("OR"):
            self.pos += 1
            b = self.parse_conj()
            self.nodes.append(Node(0, a, b, "", 0, 0, "", 0, 0, ""))
            a = len(self.nodes) - 1
        return a

    def parse(var self) throws QErr:
        """Parse the whole query and check it.

        throws QErr: a syntax error or the leftmost problem.
        """
        self.expect_kw("SELECT")
        it = self.parse_item()
        self.items.append(move it)
        while self.is_sym(","):
            self.pos += 1
            it2 = self.parse_item()
            self.items.append(move it2)
        if self.is_kw("WHERE"):
            self.pos += 1
            r = self.parse_cond()
            self.root = r
        if self.is_kw("GROUP"):
            self.pos += 1
            self.expect_kw("BY")
            if self.ck() != 0:
                raise self.err_here()
            tp = self.pos
            name = self.ct()
            self.pos += 1
            self.hasgroup = true
            c = find_col(self.names, name)
            if c < 0:
                self.problem(tp, "unknown column " + name)
            else:
                self.gcol = c
        if self.is_kw("ORDER"):
            self.pos += 1
            self.expect_kw("BY")
            self.parse_key()
            while self.is_sym(","):
                self.pos += 1
                self.parse_key()
        if self.is_kw("LIMIT"):
            self.pos += 1
            if self.ck() != 2 or self.ct().starts_with("-"):
                raise self.err_here()
            lim = self.ct().parse_int().unwrap()
            self.limit = lim
            self.pos += 1
        if self.pos < len(self.toks):
            raise self.err_here()
        if self.hasgroup or self.agg:
            for i in range(len(self.dpos)):
                if self.dcol[i] != self.gcol:
                    dp = self.dpos[i]
                    dm = "column " + self.names[self.dcol[i]] + " is not grouped"
                    self.problem(dp, dm)
        if len(self.ppos) > 0:
            var best = 0
            for i in range(len(self.ppos)):
                if self.ppos[i] < self.ppos[best]:
                    best = i
            msg = self.pmsg[best]
            raise QErr(msg)


def tname(t: int) -> str:
    """Name of a type code.

    t: 0 integer, else text.
    returns: the type name.
    """
    if t == 0:
        return "integer"
    return "text"


def find_col(names: list[str], s: str) -> int:
    """Find a column.

    names: the column names.
    s: the name sought.
    returns: its index, -1 if absent.
    """
    for i in range(len(names)):
        if names[i] == s:
            return i
    return -1


def is_digit(c: char) -> bool:
    """Whether a char is a digit.

    c: the char.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'


def is_alpha(c: char) -> bool:
    """Whether a char starts a word.

    c: the char.
    returns: true for a letter or underscore.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'


def is_alnum(c: char) -> bool:
    """Whether a char continues a word.

    c: the char.
    returns: true for a letter, digit or underscore.
    """
    return is_alpha(c) or is_digit(c)


def is_keyword(u: str) -> bool:
    """Whether an uppercase word is a keyword.

    u: the uppercase word.
    returns: true if it is.
    """
    kws = ["SELECT", "WHERE", "GROUP", "BY", "ORDER", "ASC", "DESC", "LIMIT", "AND", "OR",
           "NOT", "COUNT", "SUM", "MIN", "MAX", "AVG"]
    return kws.contains(u)


def valid_name(s: str) -> bool:
    """Whether a header name is valid.

    s: the name.
    returns: true if it is.
    """
    if len(s) == 0:
        return false
    if not is_alpha(s[0]):
        return false
    for c in s:
        if not is_alnum(c):
            return false
    return not is_keyword(s.upper())


def is_intlike(s: str) -> bool:
    """Whether a text matches -?[0-9]+.

    s: the text.
    returns: true if it does.
    """
    var i = 0
    if len(s) > 0 and s[0] == '-':
        i = 1
    if i >= len(s):
        return false
    while i < len(s):
        if not is_digit(s[i]):
            return false
        i += 1
    return true


def all_spaces(s: str) -> bool:
    """Whether a line holds only spaces.

    s: the line.
    returns: true if so.
    """
    for c in s:
        if c != ' ':
            return false
    return true


def tokenize(q: str) -> list[Tok] throws QErr:
    """Split a query into tokens.

    q: the query.
    returns: the tokens.
    throws QErr: an unexpected character or an unterminated string.
    """
    var toks: list[Tok] = []
    quote = char(39)
    n = len(q)
    var i = 0
    while i < n:
        c = q[i]
        if c == ' ':
            i += 1
            continue
        if is_alpha(c):
            var j = i + 1
            while j < n and is_alnum(q[j]):
                j += 1
            w = q[i:j]
            u = w.upper()
            if is_keyword(u):
                toks.append(Tok(1, w, u))
            else:
                toks.append(Tok(0, w, w))
            i = j
            continue
        if is_digit(c) or (c == '-' and i + 1 < n and is_digit(q[i + 1])):
            var j = i + 1
            while j < n and is_digit(q[j]):
                j += 1
            w = q[i:j]
            toks.append(Tok(2, w, w))
            i = j
            continue
        if c == quote:
            var j = i + 1
            var sb = ""
            var closed = false
            while j < n:
                d = q[j]
                if d == quote:
                    if j + 1 < n and q[j + 1] == quote:
                        sb += str(quote)
                        j += 2
                    else:
                        closed = true
                        j += 1
                        break
                else:
                    sb += str(d)
                    j += 1
            if not closed:
                raise QErr("unterminated string")
            toks.append(Tok(3, q[i:j], sb))
            i = j
            continue
        var two = ""
        if i + 1 < n:
            two = q[i:i + 2]
        if two == "<=" or two == ">=" or two == "!=":
            toks.append(Tok(4, two, two))
            i += 2
            continue
        if c == '=' or c == '<' or c == '>' or c == '(' or c == ')' or c == ',' or c == '*':
            s = str(c)
            toks.append(Tok(4, s, s))
            i += 1
            continue
        raise QErr("unexpected character " + str(c))
    return toks


def parse_row(line: str, out: var list[str]) -> bool:
    """Parse one CSV row.

    line: the row text.
    out: receives the fields.
    returns: false if the row is malformed.
    """
    n = len(line)
    var i = 0
    while true:
        if i < n and line[i] == '"':
            var j = i + 1
            var sb = ""
            var closed = false
            while j < n:
                if line[j] == '"':
                    if j + 1 < n and line[j + 1] == '"':
                        sb += "\""
                        j += 2
                    else:
                        closed = true
                        j += 1
                        break
                else:
                    sb += str(line[j])
                    j += 1
            if not closed:
                return false
            out.append(sb)
            i = j
        else:
            var j = i
            while j < n and line[j] != ',':
                if line[j] == '"':
                    return false
                j += 1
            out.append(line[i:j])
            i = j
        if i >= n:
            break
        if line[i] != ',':
            return false
        i += 1
    return true


def build_table(lines: list[str], sep: int, names: list[str]) -> Table throws QErr:
    """Build the table from the row lines.

    lines: all input lines.
    sep: the separator's index.
    names: the column names.
    returns: the table.
    throws QErr: a bad row.
    """
    var raw: list[list[str]] = []
    for i in range(1, sep):
        var fields: list[str] = []
        if not parse_row(lines[i], fields) or len(fields) != len(names):
            raise QErr(f"line {i + 1}: bad row")
        raw.append(move fields)
    ncols = len(names)
    var isint: list[bool] = []
    for c in range(ncols):
        var ok = true
        for r in range(len(raw)):
            if not is_intlike(raw[r][c]):
                ok = false
        isint.append(ok)
    var nums: list[list[int]] = []
    for r in range(len(raw)):
        var row: list[int] = []
        for c in range(ncols):
            if isint[c]:
                row.append(raw[r][c].parse_int().unwrap())
            else:
                row.append(0)
        nums.append(move row)
    return Table(names.clone(), move isint, move raw, move nums)


def int_val(k: int, v: int, t: Table, r: int) -> int:
    """Integer value of an operand.

    k: the operand kind.
    v: column index or literal.
    t: the table.
    r: the row.
    returns: the integer.
    """
    if k == 1:
        return v
    return t.nums[r][v]


def str_val(k: int, v: int, s: str, t: Table, r: int) -> str:
    """Text value of an operand.

    k: the operand kind.
    v: column index.
    s: literal text.
    t: the table.
    r: the row.
    returns: the text.
    """
    if k == 2:
        return s
    return t.raw[r][v]


def eval_node(nodes: list[Node], i: int, t: Table, r: int) -> bool:
    """Evaluate a condition node on a row.

    nodes: the nodes.
    i: the node index.
    t: the table.
    r: the row.
    returns: whether the condition holds.
    """
    kind = nodes[i].kind
    if kind == 0:
        return eval_node(nodes, nodes[i].a, t, r) or eval_node(nodes, nodes[i].b, t, r)
    if kind == 1:
        return eval_node(nodes, nodes[i].a, t, r) and eval_node(nodes, nodes[i].b, t, r)
    if kind == 2:
        return not eval_node(nodes, nodes[i].a, t, r)
    lk = nodes[i].lk
    lv = nodes[i].lv
    rk = nodes[i].rk
    rv = nodes[i].rv
    var c = 0
    if lk == 1 or (lk == 0 and t.isint[lv]):
        x = int_val(lk, lv, t, r)
        y = int_val(rk, rv, t, r)
        if x < y:
            c = -1
        elif x > y:
            c = 1
    else:
        x = str_val(lk, lv, nodes[i].ls, t, r)
        y = str_val(rk, rv, nodes[i].rs, t, r)
        if x < y:
            c = -1
        elif x > y:
            c = 1
    op = nodes[i].op
    if op == "=":
        return c == 0
    if op == "!=":
        return c != 0
    if op == "<":
        return c < 0
    if op == "<=":
        return c <= 0
    if op == ">":
        return c > 0
    return c >= 0


def key_of(t: Table, c: int, r: int) -> str:
    """Grouping key of a cell.

    t: the table.
    c: the column.
    r: the row.
    returns: the key text.
    """
    if t.isint[c]:
        return f"{t.nums[r][c]}"
    return t.raw[r][c]


def value_of(it: Item, g: list[int], t: Table) -> Val:
    """Value of an item over a group of rows.

    it: the item.
    g: the group's row indices.
    t: the table.
    returns: the value.
    """
    k = it.kind
    if k == 0:
        r = g[0]
        if t.isint[it.col]:
            return Val(0, t.nums[r][it.col], "", 1)
        return Val(1, 0, t.raw[r][it.col], 1)
    if k == 1:
        return Val(0, len(g), "", 1)
    c = it.col
    if k == 2:
        var s = 0
        for r in g:
            s += t.nums[r][c]
        return Val(0, s, "", 1)
    if len(g) == 0:
        return Val(2, 0, "", 1)
    if k == 5:
        var s2 = 0
        for r in g:
            s2 += t.nums[r][c]
        return Val(3, s2, "", len(g))
    if t.isint[c]:
        var best = t.nums[g[0]][c]
        for r in g:
            v = t.nums[r][c]
            if (k == 3 and v < best) or (k == 4 and v > best):
                best = v
        return Val(0, best, "", 1)
    var bs = t.raw[g[0]][c]
    for r in g:
        v = t.raw[r][c]
        if (k == 3 and v < bs) or (k == 4 and v > bs):
            bs = v
    return Val(1, 0, bs, 1)


def cmp_int(x: int, y: int) -> int:
    """Three-way compare of ints.

    x: the first.
    y: the second.
    returns: -1, 0 or 1.
    """
    if x < y:
        return -1
    if x > y:
        return 1
    return 0


def cmp_frac(n1: int, d1: int, n2: int, d2: int) -> int:
    """Compare two fractions exactly without overflow.

    n1: first numerator.
    d1: first denominator, positive.
    n2: second numerator.
    d2: second denominator, positive.
    returns: -1, 0 or 1.
    """
    var q1 = n1 / d1
    var r1 = n1 % d1
    if r1 < 0:
        q1 -= 1
        r1 += d1
    var q2 = n2 / d2
    var r2 = n2 % d2
    if r2 < 0:
        q2 -= 1
        r2 += d2
    if q1 != q2:
        return cmp_int(q1, q2)
    return cmp_int(r1 * d2, r2 * d1)


def cmp_val(a: Val, b: Val) -> int:
    """Three-way compare of two values.

    a: the first.
    b: the second.
    returns: -1, 0 or 1.
    """
    if a.kind == 2 or b.kind == 2:
        return 0
    if a.kind == 0:
        return cmp_int(a.n, b.n)
    if a.kind == 1:
        if a.s < b.s:
            return -1
        if a.s > b.s:
            return 1
        return 0
    return cmp_frac(a.n, a.d, b.n, b.d)


def cmp_rows(a: list[Val], b: list[Val], keys: list[Item]) -> int:
    """Compare two result rows by the order keys.

    a: key values of the first.
    b: key values of the second.
    keys: the keys.
    returns: -1, 0 or 1.
    """
    for i in range(len(keys)):
        c = cmp_val(a[i], b[i])
        if c != 0:
            if keys[i].desc:
                return -c
            return c
    return 0


def merge_sort(order: var list[int], vals: list[list[Val]], keys: list[Item]):
    """Stable sort of row indices by key values.

    order: the indices, sorted in place.
    vals: the key values of each row.
    keys: the keys.
    """
    n = len(order)
    var src = order.clone()
    var dst = order.clone()
    var width = 1
    while width < n:
        var i = 0
        while i < n:
            mid = min(i + width, n)
            hi = min(i + 2 * width, n)
            var a = i
            var b = mid
            var k = i
            while a < mid and b < hi:
                if cmp_rows(vals[src[b]], vals[src[a]], keys) < 0:
                    dst[k] = src[b]
                    b += 1
                else:
                    dst[k] = src[a]
                    a += 1
                k += 1
            while a < mid:
                dst[k] = src[a]
                a += 1
                k += 1
            while b < hi:
                dst[k] = src[b]
                b += 1
                k += 1
            i += 2 * width
        for j in range(n):
            src[j] = dst[j]
        width *= 2
    for j in range(n):
        order[j] = src[j]


def fmt_avg(n: int, d: int) -> str:
    """Format n/d with two decimals, halves away from zero.

    n: the numerator.
    d: the denominator, positive.
    returns: the text.
    """
    neg = n < 0
    a = abs(n)
    q = (a * 200 + d) / (2 * d)
    whole = q / 100
    frac = q % 100
    var s = f"{whole}."
    if frac < 10:
        s += "0"
    s += f"{frac}"
    if neg and q != 0:
        s = "-" + s
    return s


def fmt_val(v: Val) -> str:
    """Format a result value.

    v: the value.
    returns: its text.
    """
    if v.kind == 0:
        return f"{v.n}"
    if v.kind == 1:
        return v.s
    if v.kind == 2:
        return "NULL"
    return fmt_avg(v.n, v.d)


def execute(q: Q, t: Table) -> str:
    """Run a parsed query.

    q: the query.
    t: the table.
    returns: the result table text without a final newline.
    """
    var rows: list[int] = []
    for r in range(len(t.raw)):
        if q.root < 0 or eval_node(q.nodes, q.root, t, r):
            rows.append(r)
    var groups: list[list[int]] = []
    if q.hasgroup:
        var idx: dict[str, int] = {}
        for r in rows:
            k = key_of(t, q.gcol, r)
            gi = idx.get(k)
            if gi.is_some():
                groups[gi.unwrap()].append(r)
            else:
                idx.set(k, len(groups))
                var ng: list[int] = [r]
                groups.append(move ng)
    elif q.agg:
        groups.append(rows.clone())
    else:
        for r in rows:
            var one: list[int] = [r]
            groups.append(move one)
    var vals: list[list[Val]] = []
    var kvals: list[list[Val]] = []
    for g in groups:
        var rv: list[Val] = []
        for it in q.items:
            rv.append(value_of(it, g, t))
        vals.append(move rv)
        var kv: list[Val] = []
        for it in q.keys:
            kv.append(value_of(it, g, t))
        kvals.append(move kv)
    var order: list[int] = []
    for i in range(len(groups)):
        order.append(i)
    if len(q.keys) > 0:
        merge_sort(order, kvals, q.keys)
    var n = len(order)
    if q.limit >= 0 and q.limit < n:
        n = q.limit
    var hdr: list[str] = []
    for it in q.items:
        hdr.append(it.name)
    var out: list[str] = [",".join(hdr)]
    for i in range(n):
        var cells: list[str] = []
        for v in vals[order[i]]:
            cells.append(fmt_val(v))
        out.append(",".join(cells))
    return "\n".join(out)


def run_query(line: str, t: Table) -> str throws QErr:
    """Tokenize, parse, check and run one query.

    line: the query text.
    t: the table.
    returns: the result text.
    throws QErr: any query error.
    """
    toks = tokenize(line)
    var q = Q(t.names.clone(), t.isint.clone(), move toks)
    q.parse()
    return execute(q, t)


def run(lines: list[str], sep: int, names: list[str]) -> int throws QErr:
    """Build the table and run all queries.

    lines: all input lines.
    sep: the separator's index.
    names: the column names.
    returns: the exit status.
    throws QErr: a bad row.
    """
    t = build_table(lines, sep, names)
    var code = 0
    var first = true
    for i in range(sep + 1, len(lines)):
        line = lines[i]
        if all_spaces(line):
            continue
        var out = ""
        try:
            out = run_query(line, t)
        except QErr as e:
            out = "error: " + e.msg
            code = 1
        if not first:
            print("")
        first = false
        print(out)
    return code


def main() -> int:
    """Read the table and run the queries.

    returns: the exit status.
    """
    text = read_file("/dev/stdin").unwrap()
    var lines = text.split("\n")
    if len(lines) > 0 and lines[len(lines) - 1] == "":
        lines.pop()
    if len(lines) == 0:
        print("error: line 1: bad header")
        return 2
    names = lines[0].split(",")
    var okh = true
    for i in range(len(names)):
        if not valid_name(names[i]):
            okh = false
        for j in range(i):
            if names[i] == names[j]:
                okh = false
    if not okh:
        print("error: line 1: bad header")
        return 2
    var sep = -1
    for i in range(1, len(lines)):
        if sep < 0 and lines[i] == "---":
            sep = i
    if sep < 0:
        print("error: missing separator")
        return 2
    var code = 2
    try:
        code = run(lines, sep, names)
    except QErr as e:
        print("error: " + e.msg)
        code = 2
    return code
```