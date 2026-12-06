"""Run SQL-like queries on a CSV table read from stdin."""

KW = ["SELECT", "WHERE", "GROUP", "BY", "ORDER", "ASC", "DESC", "LIMIT", "AND", "OR", "NOT", "COUNT", "SUM", "MIN", "MAX", "AVG"]

class QErr:
    """A query error.

    text: the full message.
    """
    text: str

    @trait(Error)
    def message(self) -> str:
        """The report.

        returns: the text.
        """
        return self.text

@clone
class Tok:
    """A token.

    kind: 0 word, 1 integer, 2 string, 3 symbol.
    text: the value.
    raw: the source text.
    up: uppercase word.
    """
    kind: int
    text: str
    raw: str
    up: str

@clone
class Operand:
    """A condition operand.

    kind: 0 column, 1 integer, 2 string.
    col: column index or -1.
    ival: integer value.
    sval: string value.
    """
    kind: int = 1
    col: int = -1
    ival: int = 0
    sval: str = ""

@clone
class Node:
    """A condition node.

    kind: 0 or, 1 and, 2 not, 3 compare.
    a: first child.
    b: second child.
    op: the compare symbol.
    l: left operand.
    r: right operand.
    """
    kind: int
    a: int
    b: int
    op: str
    l: Operand
    r: Operand

@clone
class Item:
    """A select item or key.

    kind: 0 column, 1 aggregate.
    func: function name.
    col: column index or -1.
    name: output name.
    desc: descending key.
    """
    kind: int
    func: str
    col: int
    name: str
    desc: bool = false

class Table:
    """The table.

    names: column names.
    types: 0 integer, 1 text.
    strs: raw values by column.
    ints: integer values by column.
    nrows: row count.
    """
    names: list[str]
    types: list[int]
    strs: list[list[str]]
    ints: list[list[int]]
    nrows: int

@clone
class V:
    """A result value.

    kind: 0 int, 1 text, 2 null, 3 average.
    i: integer or sum.
    s: text.
    n: count for average.
    """
    kind: int
    i: int = 0
    s: str = ""
    n: int = 1

def is_alpha(c: char) -> bool:
    """Letter or underscore.

    c: the char.
    returns: whether it is.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'

def is_digit(c: char) -> bool:
    """Digit test.

    c: the char.
    returns: whether it is.
    """
    return c >= '0' and c <= '9'

def parse_int_text(t: str) -> int:
    """Parse -?digits.

    t: the text.
    returns: the value.
    """
    var neg = false
    var v = 0
    for k, c in enumerate(t):
        if k == 0 and c == '-':
            neg = true
        else:
            v = v * 10 - (int(c) - 48)
    if neg:
        return v
    return 0 - v

def is_int_text(t: str) -> bool:
    """Whether the text matches -?[0-9]+.

    t: the text.
    returns: whether it does.
    """
    var start = 0
    if len(t) > 0 and t[0] == '-':
        start = 1
    if len(t) <= start:
        return false
    for k in range(start, len(t)):
        if not is_digit(t[k]):
            return false
    return true

def tokenize(line: str) -> list[Tok] throws QErr:
    """Split a query into tokens.

    line: the query.
    returns: the tokens.
    throws QErr: bad character or string.
    """
    var toks: list[Tok] = []
    n = len(line)
    var i = 0
    while i < n:
        c = line[i]
        if c == ' ':
            i += 1
        elif is_alpha(c):
            var j = i
            while j < n and (is_alpha(line[j]) or is_digit(line[j])):
                j += 1
            w = line[i:j]
            toks.append(Tok(0, w, w, w.upper()))
            i = j
        elif is_digit(c) or (c == '-' and i + 1 < n and is_digit(line[i + 1])):
            var j = i + 1
            while j < n and is_digit(line[j]):
                j += 1
            t = line[i:j]
            toks.append(Tok(1, t, t, ""))
            i = j
        elif c == '\'':
            var j = i + 1
            var sb = ""
            var closed = false
            while j < n:
                if line[j] == '\'':
                    if j + 1 < n and line[j + 1] == '\'':
                        sb += "'"
                        j += 2
                    else:
                        closed = true
                        j += 1
                        break
                else:
                    sb += line[j]
                    j += 1
            if not closed:
                raise QErr("error: unterminated string")
            toks.append(Tok(2, sb, line[i:j], ""))
            i = j
        else:
            var two = ""
            if i + 1 < n:
                two = line[i:i + 2]
            if two == "<=" or two == ">=" or two == "!=":
                toks.append(Tok(3, two, two, ""))
                i += 2
            elif "=<>(),*".contains(str(c)):
                s = str(c)
                toks.append(Tok(3, s, s, ""))
                i += 1
            else:
                raise QErr(f"error: unexpected character {c}")
    return toks

class Parser:
    """Query parser and checker.

    toks: tokens.
    names: column names.
    types: column types.
    pos: current token.
    probpos: problem token indexes.
    probmsg: problem messages.
    items: select items.
    keys: order keys.
    nodes: condition nodes.
    where_: root condition or -1.
    has_group: GROUP BY present.
    has_agg: aggregate present.
    gcol: group column.
    limit: row limit or -1.
    dpos: direct column token indexes.
    dcol: direct column indexes.
    """
    toks: list[Tok]
    names: list[str]
    types: list[int]
    pos: int = 0
    probpos: list[int] = []
    probmsg: list[str] = []
    items: list[Item] = []
    keys: list[Item] = []
    nodes: list[Node] = []
    where_: int = -1
    has_group: bool = false
    has_agg: bool = false
    gcol: int = -1
    limit: int = -1
    dpos: list[int] = []
    dcol: list[int] = []

    def col_index(self, name: str) -> int:
        """Find a column.

        name: its name.
        returns: index or -1.
        """
        for k, nm in enumerate(self.names):
            if nm == name:
                return k
        return -1

    def err_at(self) -> QErr:
        """Syntax error at the current token.

        returns: the error.
        """
        if self.pos >= len(self.toks):
            return QErr("error: syntax error at end")
        return QErr(f"error: syntax error at {self.toks[self.pos].raw}")

    def kw(self, up: str) -> bool:
        """Current token is the keyword.

        up: the keyword.
        returns: whether it is.
        """
        if self.pos >= len(self.toks):
            return false
        t = self.toks[self.pos].clone()
        return t.kind == 0 and t.up == up

    def sym(self, s: str) -> bool:
        """Current token is the symbol.

        s: the symbol.
        returns: whether it is.
        """
        if self.pos >= len(self.toks):
            return false
        t = self.toks[self.pos].clone()
        return t.kind == 3 and t.text == s

    def colword(self) -> bool:
        """Current token is a column word.

        returns: whether it is.
        """
        if self.pos >= len(self.toks):
            return false
        t = self.toks[self.pos].clone()
        return t.kind == 0 and not (t.up in KW)

    def expect_sym(var self, s: str) throws QErr:
        """Consume a symbol.

        s: the symbol.
        throws QErr: not there.
        """
        if not self.sym(s):
            raise self.err_at()
        self.pos += 1

    def expect_kw(var self, s: str) throws QErr:
        """Consume a keyword.

        s: the keyword.
        throws QErr: not there.
        """
        if not self.kw(s):
            raise self.err_at()
        self.pos += 1

    def problem(var self, pos: int, msg: str):
        """Record a problem.

        pos: token index.
        msg: the message.
        """
        self.probpos.append(pos)
        self.probmsg.append(msg)

    def column(var self) -> int throws QErr:
        """Consume a column token.

        returns: its index, -1 if unknown.
        throws QErr: not a column word.
        """
        if not self.colword():
            raise self.err_at()
        name = self.toks[self.pos].text
        idx = self.col_index(name)
        if idx < 0:
            at = self.pos
            self.problem(at, f"error: unknown column {name}")
        self.pos += 1
        return idx

    def item(var self) -> Item throws QErr:
        """Parse an item.

        returns: the item.
        throws QErr: syntax error.
        """
        if self.pos >= len(self.toks):
            raise self.err_at()
        t = self.toks[self.pos].clone()
        if t.kind != 0:
            raise self.err_at()
        if t.up == "COUNT":
            self.pos += 1
            self.expect_sym("(")
            self.expect_sym("*")
            self.expect_sym(")")
            self.has_agg = true
            return Item(1, "COUNT", -1, "COUNT(*)")
        if t.up == "SUM" or t.up == "MIN" or t.up == "MAX" or t.up == "AVG":
            fpos = self.pos
            self.pos += 1
            self.expect_sym("(")
            idx = self.column()
            name = self.toks[self.pos - 1].text
            if idx >= 0 and self.types[idx] == 1 and (t.up == "SUM" or t.up == "AVG"):
                self.problem(fpos, f"error: cannot {t.up} text column {name}")
            self.expect_sym(")")
            self.has_agg = true
            return Item(1, t.up, idx, f"{t.up}({name})")
        if t.up in KW:
            raise self.err_at()
        p = self.pos
        idx = self.column()
        if idx >= 0:
            self.dpos.append(p)
            self.dcol.append(idx)
        return Item(0, "", idx, t.text)

    def operand(var self) -> Operand throws QErr:
        """Parse an operand.

        returns: the operand.
        throws QErr: syntax error.
        """
        if self.pos >= len(self.toks):
            raise self.err_at()
        t = self.toks[self.pos].clone()
        if t.kind == 1:
            self.pos += 1
            return Operand(1, -1, parse_int_text(t.text), "")
        if t.kind == 2:
            self.pos += 1
            return Operand(2, -1, 0, t.text)
        idx = self.column()
        return Operand(0, idx, 0, "")

    def otype(self, o: Operand) -> int:
        """Type of an operand.

        o: the operand.
        returns: 0 integer, 1 text, -1 none.
        """
        if o.kind == 1:
            return 0
        if o.kind == 2:
            return 1
        if o.col < 0:
            return -1
        return self.types[o.col]

    def add(var self, n: own Node) -> int:
        """Add a node.

        n: the node.
        returns: its index.
        """
        self.nodes.append(move n)
        return len(self.nodes) - 1

    def cond(var self) -> int throws QErr:
        """Parse a condition.

        returns: node index.
        throws QErr: syntax error.
        """
        var left = self.conj()
        while self.kw("OR"):
            self.pos += 1
            right = self.conj()
            left = self.add(Node(0, left, right, "", Operand(), Operand()))
        return left

    def conj(var self) -> int throws QErr:
        """Parse a conjunction.

        returns: node index.
        throws QErr: syntax error.
        """
        var left = self.neg()
        while self.kw("AND"):
            self.pos += 1
            right = self.neg()
            left = self.add(Node(1, left, right, "", Operand(), Operand()))
        return left

    def neg(var self) -> int throws QErr:
        """Parse a negation or comparison.

        returns: node index.
        throws QErr: syntax error.
        """
        if self.kw("NOT"):
            self.pos += 1
            c = self.neg()
            return self.add(Node(2, c, -1, "", Operand(), Operand()))
        if self.sym("("):
            self.pos += 1
            c = self.cond()
            self.expect_sym(")")
            return c
        l = self.operand()
        if self.pos >= len(self.toks):
            raise self.err_at()
        ct = self.toks[self.pos].clone()
        ok = ct.kind == 3 and (ct.text == "=" or ct.text == "!=" or ct.text == "<" or ct.text == "<=" or ct.text == ">" or ct.text == ">=")
        if not ok:
            raise self.err_at()
        cpos = self.pos
        self.pos += 1
        r = self.operand()
        lt = self.otype(l)
        rt = self.otype(r)
        if lt >= 0 and rt >= 0 and lt != rt:
            tn = ["integer", "text"]
            msg = f"error: cannot compare {tn[lt]} and {tn[rt]}"
            self.problem(cpos, msg)
        return self.add(Node(3, -1, -1, ct.text, l.clone(), r.clone()))

    def parse(var self) throws QErr:
        """Parse the whole query and gather problems.

        throws QErr: syntax error.
        """
        self.expect_kw("SELECT")
        while true:
            it = self.item()
            self.items.append(it.clone())
            if self.sym(","):
                self.pos += 1
            else:
                break
        if self.kw("WHERE"):
            self.pos += 1
            self.where_ = self.cond()
        if self.kw("GROUP"):
            self.pos += 1
            self.expect_kw("BY")
            self.gcol = self.column()
            self.has_group = true
        if self.kw("ORDER"):
            self.pos += 1
            self.expect_kw("BY")
            while true:
                var it = self.item()
                if self.kw("ASC"):
                    self.pos += 1
                elif self.kw("DESC"):
                    it.desc = true
                    self.pos += 1
                self.keys.append(it.clone())
                if self.sym(","):
                    self.pos += 1
                else:
                    break
        if self.kw("LIMIT"):
            self.pos += 1
            if self.pos >= len(self.toks):
                raise self.err_at()
            t = self.toks[self.pos].clone()
            if t.kind != 1 or t.text[0] == '-':
                raise self.err_at()
            self.limit = parse_int_text(t.text)
            self.pos += 1
        if self.pos < len(self.toks):
            raise self.err_at()
        if self.has_group or self.has_agg:
            for k, p in enumerate(self.dpos):
                if self.dcol[k] != self.gcol:
                    self.problem(p, f"error: column {self.names[self.dcol[k]]} is not grouped")

def int_of(o: Operand, tbl: Table, row: int) -> int:
    """Integer value of an operand.

    o: the operand.
    tbl: the table.
    row: the row.
    returns: the value.
    """
    if o.kind == 0:
        return tbl.ints[o.col][row]
    return o.ival

def str_of(o: Operand, tbl: Table, row: int) -> str:
    """Text value of an operand.

    o: the operand.
    tbl: the table.
    row: the row.
    returns: the value.
    """
    if o.kind == 0:
        return tbl.strs[o.col][row]
    return o.sval

def is_int_operand(o: Operand, tbl: Table) -> bool:
    """Whether the operand is an integer.

    o: the operand.
    tbl: the table.
    returns: whether it is.
    """
    if o.kind == 1:
        return true
    if o.kind == 2:
        return false
    return tbl.types[o.col] == 0

def eval_node(nodes: list[Node], idx: int, tbl: Table, row: int) -> bool:
    """Evaluate a condition.

    nodes: the nodes.
    idx: the node.
    tbl: the table.
    row: the row.
    returns: truth.
    """
    nd = nodes[idx]
    if nd.kind == 0:
        return eval_node(nodes, nd.a, tbl, row) or eval_node(nodes, nd.b, tbl, row)
    if nd.kind == 1:
        return eval_node(nodes, nd.a, tbl, row) and eval_node(nodes, nd.b, tbl, row)
    if nd.kind == 2:
        return not eval_node(nodes, nd.a, tbl, row)
    var c = 0
    if is_int_operand(nd.l, tbl):
        x = int_of(nd.l, tbl, row)
        y = int_of(nd.r, tbl, row)
        if x < y:
            c = -1
        elif x > y:
            c = 1
    else:
        x = str_of(nd.l, tbl, row)
        y = str_of(nd.r, tbl, row)
        if x < y:
            c = -1
        elif x > y:
            c = 1
    if nd.op == "=":
        return c == 0
    if nd.op == "!=":
        return c != 0
    if nd.op == "<":
        return c < 0
    if nd.op == "<=":
        return c <= 0
    if nd.op == ">":
        return c > 0
    return c >= 0

def eval_item(it: Item, tbl: Table, g: list[int]) -> V:
    """Evaluate an item on a group.

    it: the item.
    tbl: the table.
    g: the group's rows.
    returns: the value.
    """
    if it.kind == 0:
        r = g[0]
        if tbl.types[it.col] == 0:
            return V(0, tbl.ints[it.col][r])
        return V(1, 0, tbl.strs[it.col][r])
    if it.func == "COUNT":
        return V(0, len(g))
    if it.func == "SUM" or it.func == "AVG":
        var s = 0
        for r in g:
            s += tbl.ints[it.col][r]
        if it.func == "SUM":
            return V(0, s)
        if len(g) == 0:
            return V(2)
        return V(3, s, "", len(g))
    if len(g) == 0:
        return V(2)
    want = -1 if it.func == "MIN" else 1
    var best = g[0]
    for r in g:
        var c = 0
        if tbl.types[it.col] == 0:
            x = tbl.ints[it.col][r]
            y = tbl.ints[it.col][best]
            if x < y:
                c = -1
            elif x > y:
                c = 1
        else:
            x = tbl.strs[it.col][r]
            y = tbl.strs[it.col][best]
            if x < y:
                c = -1
            elif x > y:
                c = 1
        if c == want:
            best = r
    if tbl.types[it.col] == 0:
        return V(0, tbl.ints[it.col][best])
    return V(1, 0, tbl.strs[it.col][best])

def floor_div(a: int, n: int) -> int:
    """Floor division for positive n.

    a: dividend.
    n: positive divisor.
    returns: the floor quotient.
    """
    q = a / n
    if a % n < 0:
        return q - 1
    return q

def cmp_v(a: V, b: V) -> int:
    """Compare two values.

    a: first.
    b: second.
    returns: -1, 0 or 1.
    """
    if a.kind == 1 and b.kind == 1:
        if a.s < b.s:
            return -1
        if a.s > b.s:
            return 1
        return 0
    if a.kind == 3 and b.kind == 3:
        qa = floor_div(a.i, a.n)
        qb = floor_div(b.i, b.n)
        if qa != qb:
            return -1 if qa < qb else 1
        x = (a.i - qa * a.n) * b.n
        y = (b.i - qb * b.n) * a.n
        if x < y:
            return -1
        if x > y:
            return 1
        return 0
    if a.i < b.i:
        return -1
    if a.i > b.i:
        return 1
    return 0

def fmt_v(v: V) -> str:
    """Format a value.

    v: the value.
    returns: its text.
    """
    if v.kind == 0:
        return str(v.i)
    if v.kind == 1:
        return v.s
    if v.kind == 2:
        return "NULL"
    var a = v.i
    if a < 0:
        a = 0 - a
    r = (a * 200 + v.n) / (2 * v.n)
    ip = r / 100
    fp = r % 100
    sign = "-" if v.i < 0 and r != 0 else ""
    return f"{sign}{ip}.{fp:02d}"

def cmp_rows(keys: list[Item], kv: list[list[V]], a: int, b: int) -> int:
    """Compare two result rows by the order keys.

    keys: the keys.
    kv: key values per row.
    a: first row.
    b: second row.
    returns: -1, 0 or 1.
    """
    for k in range(len(keys)):
        var c = cmp_v(kv[a][k], kv[b][k])
        if keys[k].desc:
            c = 0 - c
        if c != 0:
            return c
    return 0

def run_query(line: str, tbl: Table) -> str:
    """Run one query.

    line: the query.
    tbl: the table.
    returns: the output text, ending in a newline.
    """
    var empty: list[Tok] = []
    var p = Parser(move empty, tbl.names.clone(), tbl.types.clone())
    try:
        toks = tokenize(line)
        p.toks = move toks
        p.parse()
    except QErr as e:
        return e.message() + "\n"
    if len(p.probpos) > 0:
        var bi = 0
        for k in range(len(p.probpos)):
            if p.probpos[k] < p.probpos[bi]:
                bi = k
        return p.probmsg[bi] + "\n"
    var rows: list[int] = []
    for r in range(tbl.nrows):
        if p.where_ < 0 or eval_node(p.nodes, p.where_, tbl, r):
            rows.append(r)
    var groups: list[list[int]] = []
    if not (p.has_group or p.has_agg):
        for r in rows:
            groups.append([r])
    elif p.has_group:
        var idx: dict[str, int] = {}
        for r in rows:
            var key = ""
            if tbl.types[p.gcol] == 0:
                key = str(tbl.ints[p.gcol][r])
            else:
                key = tbl.strs[p.gcol][r]
            match idx.get(key):
                case Some(gi):
                    groups[gi].append(r)
                case None:
                    idx.set(key, len(groups))
                    groups.append([r])
    else:
        groups.append(rows.clone())
    var vals: list[list[V]] = []
    var kvals: list[list[V]] = []
    for g in groups:
        var rv: list[V] = []
        for it in p.items:
            rv.append(eval_item(it, tbl, g))
        vals.append(move rv)
        var kr: list[V] = []
        for it in p.keys:
            kr.append(eval_item(it, tbl, g))
        kvals.append(move kr)
    var order: list[int] = [k for k in range(len(groups))]
    for i in range(1, len(order)):
        var j = i
        while j > 0 and cmp_rows(p.keys, kvals, order[j - 1], order[j]) > 0:
            order.swap(j - 1, j)
            j -= 1
    var take = len(order)
    if p.limit >= 0 and p.limit < take:
        take = p.limit
    hn = [it.name for it in p.items]
    var out = ",".join(hn) + "\n"
    for k in range(take):
        cells = [fmt_v(v) for v in vals[order[k]]]
        out += ",".join(cells) + "\n"
    return out

def parse_row(line: str) -> list[str]:
    """Split a CSV row.

    line: the row.
    returns: the fields, empty when malformed.
    """
    var fields: list[str] = []
    n = len(line)
    var i = 0
    while true:
        var f = ""
        if i < n and line[i] == '"':
            var j = i + 1
            var closed = false
            while j < n:
                if line[j] == '"':
                    if j + 1 < n and line[j + 1] == '"':
                        f += "\""
                        j += 2
                    else:
                        closed = true
                        j += 1
                        break
                else:
                    f += line[j]
                    j += 1
            if not closed:
                return []
            i = j
        else:
            while i < n and line[i] != ',' and line[i] != '"':
                f += line[i]
                i += 1
            if i < n and line[i] == '"':
                return []
        fields.append(f)
        if i >= n:
            break
        if line[i] != ',':
            return []
        i += 1
    return fields

def bad(msg: str):
    """Print a fatal error and exit 2.

    msg: the message.
    """
    print(msg)
    exit(2)

def valid_name(s: str) -> bool:
    """Header name check.

    s: the name.
    returns: whether valid.
    """
    if len(s) == 0 or is_digit(s[0]):
        return false
    for c in s:
        if not (is_alpha(c) or is_digit(c)):
            return false
    return not (s.upper() in KW)

def main() throws IoError:
    """Read the table and run the queries.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) == 0:
        bad("error: line 1: bad header")
    names = lines[0].split(",")
    var seen: set[str] = set()
    for nm in names:
        if not valid_name(nm) or nm in seen:
            bad("error: line 1: bad header")
        seen.add(nm)
    var sep = -1
    for k in range(1, len(lines)):
        if lines[k] == "---":
            sep = k
            break
    if sep < 0:
        bad("error: missing separator")
    var strs: list[list[str]] = [[] for _ in names]
    for k in range(1, sep):
        fs = parse_row(lines[k])
        if len(fs) != len(names):
            bad(f"error: line {k + 1}: bad row")
        for c in range(len(names)):
            strs[c].append(fs[c])
    var types: list[int] = []
    var ints: list[list[int]] = []
    for c in range(len(names)):
        var all_int = true
        for v in strs[c]:
            if not is_int_text(v):
                all_int = false
                break
        var col: list[int] = []
        if all_int:
            types.append(0)
            for v in strs[c]:
                col.append(parse_int_text(v))
        else:
            types.append(1)
        ints.append(move col)
    tbl = Table(names.clone(), move types, move strs, move ints, sep - 1)
    var blocks: list[str] = []
    var any_err = false
    for k in range(sep + 1, len(lines)):
        ln = lines[k]
        var blank = true
        for c in ln:
            if c != ' ':
                blank = false
        if blank:
            continue
        res = run_query(ln, tbl)
        if res.starts_with("error:"):
            any_err = true
        blocks.append(res)
    if len(blocks) > 0:
        text = "\n".join(blocks)
        print(text[0:len(text) - 1])
    if any_err:
        exit(1)
