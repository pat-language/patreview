The compiler output was cut off after the docstring warnings, so I couldn't see the real error and I'm guessing. I gave every function and method a full docstring (parameters and `returns:`) so those warnings stop burying any real error. The code is otherwise unchanged. If it still fails, please send the lines that start with `error:`.

```pat
"""Run SQL-like queries on a CSV table read from stdin."""

def is_letter(c: char) -> bool:
    """Tell whether a character is a letter or an underscore.

    c: the character.
    returns: true for a letter or an underscore.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'

def is_digit(c: char) -> bool:
    """Tell whether a character is a decimal digit.

    c: the character.
    returns: true for a digit.
    """
    return c >= '0' and c <= '9'

def is_keyword(w: str) -> bool:
    """Tell whether a word is a keyword in any case.

    w: the word.
    returns: true for a keyword.
    """
    up = w.upper()
    return up in ["SELECT", "WHERE", "GROUP", "BY", "ORDER", "ASC", "DESC", "LIMIT", "AND", "OR", "NOT", "COUNT", "SUM", "MIN", "MAX", "AVG"]

def is_ident(w: str) -> bool:
    """Tell whether a text is an identifier.

    w: the text.
    returns: true for an identifier.
    """
    if len(w) == 0:
        return false
    if not is_letter(w[0]):
        return false
    for c in w:
        if not (is_letter(c) or is_digit(c)):
            return false
    return true

def is_int_text(s: str) -> bool:
    """Tell whether a text matches -?[0-9]+.

    s: the text.
    returns: true for an integer text.
    """
    n = len(s)
    var i = 0
    if n > 0 and s[0] == '-':
        i = 1
    if i >= n:
        return false
    while i < n:
        if not is_digit(s[i]):
            return false
        i += 1
    return true

def is_blank(s: str) -> bool:
    """Tell whether a text holds only spaces.

    s: the text.
    returns: true when blank.
    """
    for c in s:
        if c != ' ':
            return false
    return true

def agg_code(v: str) -> int:
    """Give the item kind of an aggregate keyword.

    v: the uppercase keyword.
    returns: 1 to 5 for an aggregate, 0 otherwise.
    """
    if v == "COUNT":
        return 1
    if v == "SUM":
        return 2
    if v == "MIN":
        return 3
    if v == "MAX":
        return 4
    if v == "AVG":
        return 5
    return 0

def op_code(s: str) -> int:
    """Give the code of a comparison symbol.

    s: the symbol.
    returns: 0 to 5, or -1 when it is not a comparison.
    """
    if s == "=":
        return 0
    if s == "!=":
        return 1
    if s == "<":
        return 2
    if s == "<=":
        return 3
    if s == ">":
        return 4
    if s == ">=":
        return 5
    return -1

def type_name(t: int) -> str:
    """Give the name of a type code.

    t: 0 for integer, 1 for text.
    returns: the name.
    """
    if t == 0:
        return "integer"
    return "text"

def floor_div(a: int, b: int) -> int:
    """Floor division by a positive divisor.

    a: the dividend.
    b: the positive divisor.
    returns: the floor of a over b.
    """
    q = a / b
    if a % b < 0:
        return q - 1
    return q

def cmp_frac(n1: int, d1: int, n2: int, d2: int) -> int:
    """Compare two fractions with positive denominators.

    n1: first numerator.
    d1: first denominator.
    n2: second numerator.
    d2: second denominator.
    returns: -1, 0 or 1.
    """
    q1 = floor_div(n1, d1)
    q2 = floor_div(n2, d2)
    if q1 != q2:
        if q1 < q2:
            return -1
        return 1
    r1 = (n1 - q1 * d1) * d2
    r2 = (n2 - q2 * d2) * d1
    if r1 < r2:
        return -1
    if r1 > r2:
        return 1
    return 0

def fmt_avg(s: int, c: int) -> str:
    """Format s over c with two decimals, halves away from zero.

    s: the sum.
    c: the positive count.
    returns: the text.
    """
    a = abs(s)
    v = (2 * a * 100 + c) / (2 * c)
    ip = v / 100
    fp = v % 100
    var sign = ""
    if s < 0 and v != 0:
        sign = "-"
    return f"{sign}{ip}.{fp:02d}"

class Tok:
    """A token: kind 0 keyword, 1 column, 2 integer, 3 string, 4 symbol.

    kind: its kind.
    raw: the text as written.
    val: uppercase keyword, string value, or the raw text.
    ival: the integer value.
    """
    kind: int
    raw: str
    val: str
    ival: int

class Operand:
    """A comparison operand: kind 0 column, 1 integer, 2 string.

    kind: its kind.
    col: column index or -1.
    ival: integer literal.
    sval: string literal.
    """
    kind: int
    col: int
    ival: int
    sval: str

class Node:
    """A condition node: 0 AND, 1 OR, 2 NOT, 3 compare.

    kind: its kind.
    a: first child or left operand.
    b: second child or right operand.
    op: comparison code.
    cpos: token position of the compare.
    """
    kind: int
    a: int
    b: int
    op: int
    cpos: int

class Item:
    """A select item or key: 0 column, 1 COUNT, 2 SUM, 3 MIN, 4 MAX, 5 AVG.

    kind: its kind.
    col: column index or -1.
    name: column name or star.
    tokpos: its first token position.
    desc: descending key.
    """
    kind: int
    col: int
    name: str
    tokpos: int
    desc: bool

class Table:
    """The CSV table.

    names: column names.
    is_int: integer column flags.
    icols: integer values by column.
    scols: raw text values by column.
    nrows: row count.
    """
    names: list[str]
    is_int: list[bool]
    icols: list[list[int]]
    scols: list[list[str]]
    nrows: int

class KeyData:
    """Precomputed sort keys.

    kn: numerators by key and group.
    kd: denominators by key and group.
    ks: texts by key and group.
    ktext: key is text.
    desc: key is descending.
    """
    kn: list[list[int]]
    kd: list[list[int]]
    ks: list[list[str]]
    ktext: list[bool]
    desc: list[bool]

class Q:
    """A query under parsing.

    toks: tokens.
    pos: current token.
    names: column names.
    is_int: integer column flags.
    nodes: condition nodes.
    opers: operands.
    items: select items.
    keys: order keys.
    where_root: root node or -1.
    group_col: group column or -1.
    has_group: has GROUP BY.
    limit: limit or -1.
    has_agg: has an aggregate.
    syn: syntax error text or empty.
    perr_pos: leftmost problem token.
    perr_msg: its message.
    """
    toks: list[Tok]
    pos: int
    names: list[str]
    is_int: list[bool]
    nodes: list[Node]
    opers: list[Operand]
    items: list[Item]
    keys: list[Item]
    where_root: int
    group_col: int
    has_group: bool
    limit: int
    has_agg: bool
    syn: str
    perr_pos: int
    perr_msg: str

    def raw_at(self) -> str:
        """Give the text of the current token.

        returns: the token text, or end.
        """
        if self.pos >= len(self.toks):
            return "end"
        return self.toks[self.pos].raw

    def fail(var self):
        """Record a syntax error at the current token."""
        r = self.raw_at()
        self.syn = f"error: syntax error at {r}"

    def prob(var self, p: int, msg: str):
        """Record a problem when it is the leftmost.

        p: the token position.
        msg: the error line.
        """
        if p < self.perr_pos:
            self.perr_pos = p
            self.perr_msg = msg

    def is_kw(self, w: str) -> bool:
        """Tell whether the current token is a keyword.

        w: the uppercase keyword.
        returns: true when it matches.
        """
        if self.pos >= len(self.toks):
            return false
        return self.toks[self.pos].kind == 0 and self.toks[self.pos].val == w

    def is_sym(self, w: str) -> bool:
        """Tell whether the current token is a symbol.

        w: the symbol.
        returns: true when it matches.
        """
        if self.pos >= len(self.toks):
            return false
        return self.toks[self.pos].kind == 4 and self.toks[self.pos].val == w

    def find_col(self, name: str) -> int:
        """Find a column.

        name: the column name.
        returns: its index or -1.
        """
        for i in range(len(self.names)):
            if self.names[i] == name:
                return i
        return -1

    def otype(self, o: int) -> int:
        """Give the type code of an operand.

        o: the operand index.
        returns: 0 integer, 1 text, -1 unknown.
        """
        k = self.opers[o].kind
        if k == 1:
            return 0
        if k == 2:
            return 1
        c = self.opers[o].col
        if c < 0:
            return -1
        if self.is_int[c]:
            return 0
        return 1

    def parse_item(var self, is_key: bool):
        """Parse an item, and a direction for a key.

        is_key: parse an order key.
        """
        if self.pos >= len(self.toks):
            self.fail()
            return
        start = self.pos
        kind = self.toks[start].kind
        val = self.toks[start].val
        var ik = 0
        var col = -1
        var name = ""
        if kind == 1:
            name = self.toks[start].raw
            col = self.find_col(name)
            if col < 0:
                self.prob(start, f"error: unknown column {name}")
            self.pos += 1
        else:
            if kind == 0 and agg_code(val) > 0:
                ik = agg_code(val)
                self.pos += 1
                if not self.is_sym("("):
                    self.fail()
                    return
                self.pos += 1
                if ik == 1:
                    if not self.is_sym("*"):
                        self.fail()
                        return
                    self.pos += 1
                    name = "*"
                else:
                    if self.pos >= len(self.toks) or self.toks[self.pos].kind != 1:
                        self.fail()
                        return
                    name = self.toks[self.pos].raw
                    col = self.find_col(name)
                    if col < 0:
                        self.prob(self.pos, f"error: unknown column {name}")
                    else:
                        if (ik == 2 or ik == 5) and not self.is_int[col]:
                            self.prob(start, f"error: cannot {val} text column {name}")
                    self.pos += 1
                if not self.is_sym(")"):
                    self.fail()
                    return
                self.pos += 1
                self.has_agg = true
            else:
                self.fail()
                return
        var desc = false
        if is_key:
            if self.is_kw("ASC"):
                self.pos += 1
            else:
                if self.is_kw("DESC"):
                    desc = true
                    self.pos += 1
        if is_key:
            self.keys.append(Item(ik, col, name, start, desc))
        else:
            self.items.append(Item(ik, col, name, start, desc))

    def parse_operand(var self) -> int:
        """Parse an operand.

        returns: its index, or -1 on a syntax error.
        """
        if self.pos >= len(self.toks):
            self.fail()
            return -1
        p = self.pos
        kind = self.toks[p].kind
        if kind == 1:
            name = self.toks[p].raw
            col = self.find_col(name)
            if col < 0:
                self.prob(p, f"error: unknown column {name}")
            self.pos += 1
            self.opers.append(Operand(0, col, 0, ""))
            return len(self.opers) - 1
        if kind == 2:
            iv = self.toks[p].ival
            self.pos += 1
            self.opers.append(Operand(1, -1, iv, ""))
            return len(self.opers) - 1
        if kind == 3:
            sv = self.toks[p].val
            self.pos += 1
            self.opers.append(Operand(2, -1, 0, sv))
            return len(self.opers) - 1
        self.fail()
        return -1

    def parse_neg(var self) -> int:
        """Parse a neg.

        returns: its node index, or -1 on a syntax error.
        """
        if self.is_kw("NOT"):
            self.pos += 1
            c = self.parse_neg()
            if self.syn != "":
                return -1
            self.nodes.append(Node(2, c, -1, 0, 0))
            return len(self.nodes) - 1
        if self.is_sym("("):
            self.pos += 1
            c = self.parse_cond()
            if self.syn != "":
                return -1
            if not self.is_sym(")"):
                self.fail()
                return -1
            self.pos += 1
            return c
        lo = self.parse_operand()
        if self.syn != "":
            return -1
        cpos = self.pos
        if self.pos >= len(self.toks) or self.toks[self.pos].kind != 4:
            self.fail()
            return -1
        sym = self.toks[self.pos].val
        op = op_code(sym)
        if op < 0:
            self.fail()
            return -1
        self.pos += 1
        ro = self.parse_operand()
        if self.syn != "":
            return -1
        lt = self.otype(lo)
        rt = self.otype(ro)
        if lt >= 0 and rt >= 0 and lt != rt:
            ln = type_name(lt)
            rn = type_name(rt)
            self.prob(cpos, f"error: cannot compare {ln} and {rn}")
        self.nodes.append(Node(3, lo, ro, op, cpos))
        return len(self.nodes) - 1

    def parse_conj(var self) -> int:
        """Parse a conj.

        returns: its node index, or -1 on a syntax error.
        """
        left = self.parse_neg()
        if self.syn != "":
            return -1
        var cur = left
        while self.is_kw("AND"):
            self.pos += 1
            r = self.parse_neg()
            if self.syn != "":
                return -1
            self.nodes.append(Node(0, cur, r, 0, 0))
            cur = len(self.nodes) - 1
        return cur

    def parse_cond(var self) -> int:
        """Parse a cond.

        returns: its node index, or -1 on a syntax error.
        """
        left = self.parse_conj()
        if self.syn != "":
            return -1
        var cur = left
        while self.is_kw("OR"):
            self.pos += 1
            r = self.parse_conj()
            if self.syn != "":
                return -1
            self.nodes.append(Node(1, cur, r, 0, 0))
            cur = len(self.nodes) - 1
        return cur

    def parse_query(var self):
        """Parse the whole query."""
        if not self.is_kw("SELECT"):
            self.fail()
            return
        self.pos += 1
        self.parse_item(false)
        if self.syn != "":
            return
        while self.is_sym(","):
            self.pos += 1
            self.parse_item(false)
            if self.syn != "":
                return
        if self.is_kw("WHERE"):
            self.pos += 1
            root = self.parse_cond()
            if self.syn != "":
                return
            self.where_root = root
        if self.is_kw("GROUP"):
            self.pos += 1
            if not self.is_kw("BY"):
                self.fail()
                return
            self.pos += 1
            if self.pos >= len(self.toks) or self.toks[self.pos].kind != 1:
                self.fail()
                return
            name = self.toks[self.pos].raw
            col = self.find_col(name)
            if col < 0:
                self.prob(self.pos, f"error: unknown column {name}")
            self.group_col = col
            self.has_group = true
            self.pos += 1
        if self.is_kw("ORDER"):
            self.pos += 1
            if not self.is_kw("BY"):
                self.fail()
                return
            self.pos += 1
            self.parse_item(true)
            if self.syn != "":
                return
            while self.is_sym(","):
                self.pos += 1
                self.parse_item(true)
                if self.syn != "":
                    return
        if self.is_kw("LIMIT"):
            self.pos += 1
            if self.pos >= len(self.toks) or self.toks[self.pos].kind != 2 or self.toks[self.pos].raw.starts_with("-"):
                self.fail()
                return
            self.limit = self.toks[self.pos].ival
            self.pos += 1
        if self.pos < len(self.toks):
            self.fail()

    def check_grouping(var self):
        """Register the not-grouped problems."""
        if not (self.has_group or self.has_agg):
            return
        for k in range(len(self.items)):
            if self.items[k].kind == 0 and self.items[k].col >= 0 and self.items[k].col != self.group_col:
                self.prob(self.items[k].tokpos, f"error: column {self.items[k].name} is not grouped")
        for k in range(len(self.keys)):
            if self.keys[k].kind == 0 and self.keys[k].col >= 0 and self.keys[k].col != self.group_col:
                self.prob(self.keys[k].tokpos, f"error: column {self.keys[k].name} is not grouped")

def tokenize(s: str, toks: var list[Tok]) -> str:
    """Split a query into tokens.

    s: the query.
    toks: receives the tokens.
    returns: an error line, or an empty string.
    """
    n = len(s)
    var i = 0
    while i < n:
        c = s[i]
        var done = false
        if c == ' ':
            i += 1
            done = true
        if (not done) and is_letter(c):
            var j = i
            while j < n and (is_letter(s[j]) or is_digit(s[j])):
                j += 1
            w = s[i:j]
            up = w.upper()
            if is_keyword(w):
                toks.append(Tok(0, w, up, 0))
            else:
                toks.append(Tok(1, w, w, 0))
            i = j
            done = true
        if (not done) and (is_digit(c) or (c == '-' and i + 1 < n and is_digit(s[i + 1]))):
            var j = i + 1
            while j < n and is_digit(s[j]):
                j += 1
            w = s[i:j]
            toks.append(Tok(2, w, w, w.parse_int().unwrap()))
            i = j
            done = true
        if (not done) and str(c) == "'":
            var j = i + 1
            var sv = ""
            var closed = false
            while j < n and not closed:
                if str(s[j]) == "'":
                    if j + 1 < n and str(s[j + 1]) == "'":
                        sv += "'"
                        j += 2
                    else:
                        closed = true
                        j += 1
                else:
                    sv += str(s[j])
                    j += 1
            if not closed:
                return "error: unterminated string"
            toks.append(Tok(3, s[i:j], sv, 0))
            i = j
            done = true
        if not done:
            var two = ""
            if i + 1 < n:
                two = s[i:i + 2]
            one = s[i:i + 1]
            if two == "<=" or two == ">=" or two == "!=":
                toks.append(Tok(4, two, two, 0))
                i += 2
                done = true
            if (not done) and "=<>(),*".contains(one):
                toks.append(Tok(4, one, one, 0))
                i += 1
                done = true
            if not done:
                return f"error: unexpected character {c}"
    return ""

def eval_node(q: Q, t: Table, i: int, r: int) -> bool:
    """Evaluate a condition node on a row.

    q: the parsed query.
    t: the table.
    i: the node index.
    r: the row index.
    returns: whether the condition holds.
    """
    k = q.nodes[i].kind
    if k == 0:
        return eval_node(q, t, q.nodes[i].a, r) and eval_node(q, t, q.nodes[i].b, r)
    if k == 1:
        return eval_node(q, t, q.nodes[i].a, r) or eval_node(q, t, q.nodes[i].b, r)
    if k == 2:
        return not eval_node(q, t, q.nodes[i].a, r)
    lo = q.nodes[i].a
    ro = q.nodes[i].b
    var c = 0
    if q.otype(lo) == 0:
        var x = q.opers[lo].ival
        if q.opers[lo].kind == 0:
            x = t.icols[q.opers[lo].col][r]
        var y = q.opers[ro].ival
        if q.opers[ro].kind == 0:
            y = t.icols[q.opers[ro].col][r]
        if x < y:
            c = -1
        if x > y:
            c = 1
    else:
        var x = q.opers[lo].sval
        if q.opers[lo].kind == 0:
            x = t.scols[q.opers[lo].col][r]
        var y = q.opers[ro].sval
        if q.opers[ro].kind == 0:
            y = t.scols[q.opers[ro].col][r]
        if x < y:
            c = -1
        if x > y:
            c = 1
    opc = q.nodes[i].op
    if opc == 0:
        return c == 0
    if opc == 1:
        return c != 0
    if opc == 2:
        return c < 0
    if opc == 3:
        return c <= 0
    if opc == 4:
        return c > 0
    return c >= 0

def item_num(t: Table, it: Item, g: list[int]) -> int:
    """Give the numeric value of an item over a group.

    t: the table.
    it: the item.
    g: the group's row indices.
    returns: the value (the sum for AVG).
    """
    k = it.kind
    if k == 1:
        return len(g)
    c = it.col
    if k == 0:
        return t.icols[c][g[0]]
    if k == 2 or k == 5:
        var s = 0
        for r in g:
            s += t.icols[c][r]
        return s
    if len(g) == 0:
        return 0
    var best = t.icols[c][g[0]]
    for r in g:
        v = t.icols[c][r]
        if k == 3 and v < best:
            best = v
        if k == 4 and v > best:
            best = v
    return best

def item_str(t: Table, it: Item, g: list[int]) -> str:
    """Give the text value of a text item over a group.

    t: the table.
    it: the item.
    g: the group's row indices.
    returns: the value.
    """
    c = it.col
    if len(g) == 0:
        return ""
    if it.kind == 0:
        return t.scols[c][g[0]]
    var best = t.scols[c][g[0]]
    for r in g:
        v = t.scols[c][r]
        if it.kind == 3 and v < best:
            best = v
        if it.kind == 4 and v > best:
            best = v
    return best

def item_is_text(t: Table, it: Item) -> bool:
    """Tell whether an item has a text value.

    t: the table.
    it: the item.
    returns: true for text.
    """
    return (it.kind == 0 or it.kind == 3 or it.kind == 4) and not t.is_int[it.col]

def item_name(it: Item) -> str:
    """Give the header name of an item.

    it: the item.
    returns: the name.
    """
    if it.kind == 0:
        return it.name
    fname = ["", "COUNT", "SUM", "MIN", "MAX", "AVG"][it.kind]
    return f"{fname}({it.name})"

def item_text(t: Table, it: Item, g: list[int]) -> str:
    """Give the printed value of an item over a group.

    t: the table.
    it: the item.
    g: the group's row indices.
    returns: the text.
    """
    if it.kind >= 3 and len(g) == 0:
        return "NULL"
    if item_is_text(t, it):
        return item_str(t, it, g)
    if it.kind == 5:
        return fmt_avg(item_num(t, it, g), len(g))
    return str(item_num(t, it, g))

def cmp_groups(kdat: KeyData, a: int, b: int) -> int:
    """Compare two result rows by the keys.

    kdat: the key values.
    a: first result row.
    b: second result row.
    returns: -1, 0 or 1.
    """
    for ki in range(len(kdat.ktext)):
        var c = 0
        if kdat.ktext[ki]:
            x = kdat.ks[ki][a]
            y = kdat.ks[ki][b]
            if x < y:
                c = -1
            if x > y:
                c = 1
        else:
            c = cmp_frac(kdat.kn[ki][a], kdat.kd[ki][a], kdat.kn[ki][b], kdat.kd[ki][b])
        if c != 0:
            if kdat.desc[ki]:
                return -c
            return c
    return 0

def merge_sort(xs: list[int], kdat: KeyData) -> list[int]:
    """Stable merge sort of result row indices.

    xs: the indices.
    kdat: the key values.
    returns: the sorted indices.
    """
    n = len(xs)
    if n <= 1:
        return xs.clone()
    mid = n / 2
    left = merge_sort(xs[0:mid], kdat)
    right = merge_sort(xs[mid:n], kdat)
    var out: list[int] = []
    var i = 0
    var j = 0
    while i < len(left) and j < len(right):
        if cmp_groups(kdat, right[j], left[i]) < 0:
            out.append(right[j])
            j += 1
        else:
            out.append(left[i])
            i += 1
    while i < len(left):
        out.append(left[i])
        i += 1
    while j < len(right):
        out.append(right[j])
        j += 1
    return out

def run_query(line: str, t: Table) -> bool:
    """Run one query and print its result.

    line: the query.
    t: the table.
    returns: true when the result is an error.
    """
    var toks: list[Tok] = []
    err = tokenize(line, toks)
    if err != "":
        print(err)
        return true
    var q = Q(toks = move toks, pos = 0, names = t.names.clone(), is_int = t.is_int.clone(), nodes = [], opers = [], items = [], keys = [], where_root = -1, group_col = -1, has_group = false, limit = -1, has_agg = false, syn = "", perr_pos = 1000000000, perr_msg = "")
    q.parse_query()
    if q.syn != "":
        print(q.syn)
        return true
    q.check_grouping()
    if q.perr_pos < 1000000000:
        print(q.perr_msg)
        return true
    var filtered: list[int] = []
    for r in range(t.nrows):
        if q.where_root < 0 or eval_node(q, t, q.where_root, r):
            filtered.append(r)
    var groups: list[list[int]] = []
    if q.has_group:
        var gidx: dict[str, int] = {}
        gc = q.group_col
        for r in filtered:
            var key = t.scols[gc][r]
            if t.is_int[gc]:
                key = str(t.icols[gc][r])
            g = gidx.get(key).unwrap_or(-1)
            if g >= 0:
                groups[g].append(r)
            else:
                gidx.set(key, len(groups))
                groups.append([r])
    else:
        if q.has_agg:
            groups.append(filtered.clone())
        else:
            for r in filtered:
                groups.append([r])
    m = len(groups)
    base = [gi for gi in range(m)]
    var order: list[int] = []
    if len(q.keys) > 0:
        var kn: list[list[int]] = []
        var kd: list[list[int]] = []
        var ks: list[list[str]] = []
        var ktext: list[bool] = []
        var kdesc: list[bool] = []
        for ki in range(len(q.keys)):
            var rn: list[int] = []
            var rd: list[int] = []
            var rs: list[str] = []
            txt = item_is_text(t, q.keys[ki])
            for gi in range(m):
                if txt:
                    rs.append(item_str(t, q.keys[ki], groups[gi]))
                    rn.append(0)
                    rd.append(1)
                else:
                    var dd = 1
                    if q.keys[ki].kind == 5:
                        dd = max(len(groups[gi]), 1)
                    rn.append(item_num(t, q.keys[ki], groups[gi]))
                    rd.append(dd)
                    rs.append("")
            kn.append(move rn)
            kd.append(move rd)
            ks.append(move rs)
            ktext.append(txt)
            kdesc.append(q.keys[ki].desc)
        kdat = KeyData(move kn, move kd, move ks, move ktext, move kdesc)
        order = merge_sort(base, kdat)
    else:
        order = base.clone()
    var cnt = len(order)
    if q.limit >= 0 and q.limit < cnt:
        cnt = q.limit
    var head: list[str] = []
    for k in range(len(q.items)):
        head.append(item_name(q.items[k]))
    print(",".join(head))
    for oi in range(cnt):
        gi = order[oi]
        var parts: list[str] = []
        for k in range(len(q.items)):
            parts.append(item_text(t, q.items[k], groups[gi]))
        print(",".join(parts))
    return false

def parse_row(line: str) -> list[str]:
    """Split a CSV row into fields.

    line: the row text.
    returns: the fields, or an empty list when malformed.
    """
    n = len(line)
    var fields: list[str] = []
    var i = 0
    var more = true
    while more:
        var cur = ""
        if i < n and line[i] == '"':
            i += 1
            var closed = false
            while i < n and not closed:
                if line[i] == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        cur += str(line[i])
                        i += 2
                    else:
                        closed = true
                        i += 1
                else:
                    cur += str(line[i])
                    i += 1
            if not closed:
                return []
        else:
            while i < n and line[i] != ',':
                if line[i] == '"':
                    return []
                cur += str(line[i])
                i += 1
        fields.append(cur)
        if i >= n:
            more = false
        else:
            if line[i] != ',':
                return []
            i += 1
    return fields

def main() throws IoError:
    """Read the table and run the queries.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) == 0:
        print("error: line 1: bad header")
        exit(2)
    hnames = lines[0].split(",")
    var seen: set[str] = set()
    var bad = false
    for h in hnames:
        if (not is_ident(h)) or is_keyword(h) or (h in seen):
            bad = true
        seen.add(h)
    if bad:
        print("error: line 1: bad header")
        exit(2)
    var sep = -1
    for i in range(1, len(lines)):
        if sep < 0 and lines[i] == "---":
            sep = i
    if sep < 0:
        print("error: missing separator")
        exit(2)
    ncols = len(hnames)
    var rows: list[list[str]] = []
    for i in range(1, sep):
        fields = parse_row(lines[i])
        if len(fields) == 0 or len(fields) != ncols:
            ln = i + 1
            print(f"error: line {ln}: bad row")
            exit(2)
        rows.append(move fields)
    var is_int: list[bool] = []
    var icols: list[list[int]] = []
    var scols: list[list[str]] = []
    for c in range(ncols):
        var ok = true
        for r in range(len(rows)):
            if not is_int_text(rows[r][c]):
                ok = false
        var iv: list[int] = []
        var sv: list[str] = []
        for r in range(len(rows)):
            sv.append(rows[r][c])
            if ok:
                iv.append(rows[r][c].parse_int().unwrap())
        is_int.append(ok)
        icols.append(move iv)
        scols.append(move sv)
    t = Table(hnames.clone(), move is_int, move icols, move scols, len(rows))
    var any_err = false
    var printed = false
    for i in range(sep + 1, len(lines)):
        if not is_blank(lines[i]):
            if printed:
                print("")
            printed = true
            if run_query(lines[i], t):
                any_err = true
    if any_err:
        exit(1)
```