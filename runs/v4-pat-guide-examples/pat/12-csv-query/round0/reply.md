```pat
"""Run SQL-like queries on a CSV table read from stdin."""

class QErr:
    """A query error carrying its full message line.

    msg: the message.
    """
    msg: str

    @trait(Error)
    def message(self) -> str:
        """The message.

        returns: the text.
        """
        return self.msg

class Token:
    """A query token.

    kind: word, kw, int, str or sym.
    text: the text as written.
    up: uppercase text of a word.
    val: the content of a string.
    ival: the value of an integer.
    """
    kind: str
    text: str
    up: str
    val: str
    ival: int

class Operand:
    """A comparison operand.

    kind: col, int, str or none.
    text: column name or string value.
    ival: integer value.
    tok: token index.
    """
    kind: str
    text: str
    ival: int
    tok: int

class Node:
    """A condition tree node.

    kind: or, and, not or cmp.
    a: first child.
    b: second child.
    op: the comparison.
    optok: the comparison token index.
    lo: left operand.
    ro: right operand.
    """
    kind: str
    a: int
    b: int
    op: str
    optok: int
    lo: Operand
    ro: Operand

class Item:
    """A select item or order key.

    kind: col or an uppercase aggregate name.
    col: the column name or *.
    tok: the column token index.
    ftok: the function token index.
    desc: descending order.
    """
    kind: str
    col: str
    tok: int
    ftok: int
    desc: bool

class Parser:
    """The parse state and result.

    toks: tokens.
    pos: current token.
    nodes: condition nodes.
    sel: select items.
    okeys: order keys.
    group: group by column.
    gtok: its token index.
    has_group: whether grouped.
    has_where: whether filtered.
    root: root condition node.
    limit: the limit.
    has_limit: whether limited.
    """
    toks: list[Token]
    pos: int
    nodes: list[Node]
    sel: list[Item]
    okeys: list[Item]
    group: str
    gtok: int
    has_group: bool
    has_where: bool
    root: int
    limit: int
    has_limit: bool

class Col:
    """A table column.

    name: its name.
    is_int: whether integer.
    ints: integer values.
    strs: text values.
    """
    name: str
    is_int: bool
    ints: list[int]
    strs: list[str]

class Val:
    """A result value.

    kind: 0 int, 1 text, 2 average, 3 null.
    i: integer or numerator.
    d: denominator.
    s: text.
    """
    kind: int
    i: int
    d: int
    s: str

def is_alpha(c: char) -> bool:
    """Letter test.

    c: the char.
    returns: true for an ASCII letter.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z')

def is_digit(c: char) -> bool:
    """Digit test.

    c: the char.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def is_wordch(c: char) -> bool:
    """Word char test.

    c: the char.
    returns: true for letter, digit or underscore.
    """
    return is_alpha(c) or is_digit(c) or c == '_'

def is_keyword(up: str) -> bool:
    """Keyword test.

    up: uppercase word.
    returns: true for a keyword.
    """
    return up in ["SELECT", "WHERE", "GROUP", "BY", "ORDER", "ASC", "DESC", "LIMIT", "AND", "OR", "NOT", "COUNT", "SUM", "MIN", "MAX", "AVG"]

def valid_ident(s: str) -> bool:
    """Identifier test.

    s: the text.
    returns: true when it matches the word pattern.
    """
    if len(s) == 0:
        return false
    if not (is_alpha(s[0]) or s[0] == '_'):
        return false
    for c in s:
        if not is_wordch(c):
            return false
    return true

def valid_int(s: str) -> bool:
    """Integer text test.

    s: the text.
    returns: true when it matches -?[0-9]+.
    """
    var start = 0
    if len(s) > 0 and s[0] == '-':
        start = 1
    if len(s) <= start:
        return false
    for i in range(start, len(s)):
        if not is_digit(s[i]):
            return false
    return true

def parse_num(s: str) -> int:
    """Parse a valid integer text.

    s: the text.
    returns: its value.
    """
    var neg = false
    var start = 0
    if s[0] == '-':
        neg = true
        start = 1
    var v = 0
    for i in range(start, len(s)):
        d = int(s[i]) - 48
        v = v * 10 - d
    if not neg:
        v = -v
    return v

def blank(q: str) -> bool:
    """Blank line test.

    q: the line.
    returns: true when only spaces.
    """
    for c in q:
        if c != ' ':
            return false
    return true

def join_chars(cs: list[char]) -> str:
    """Join chars.

    cs: the chars.
    returns: the string.
    """
    return "".join([str(c) for c in cs])

def parse_row(line: str, ncols: int) -> Option[list[str]]:
    """Parse a CSV row.

    line: the text.
    ncols: the expected field count.
    returns: the fields, or None when malformed.
    """
    cs = list(line)
    n = len(cs)
    dq = char(34)
    var fields: list[str] = []
    var pos = 0
    while true:
        var val = ""
        if pos < n and cs[pos] == dq:
            pos += 1
            var closed = false
            while pos < n:
                if cs[pos] == dq:
                    if pos + 1 < n and cs[pos + 1] == dq:
                        val += str(dq)
                        pos += 2
                    else:
                        pos += 1
                        closed = true
                        break
                else:
                    val += str(cs[pos])
                    pos += 1
            if not closed:
                return None
            if pos < n and cs[pos] != ',':
                return None
        else:
            while pos < n and cs[pos] != ',':
                if cs[pos] == dq:
                    return None
                val += str(cs[pos])
                pos += 1
        fields.append(val)
        if pos >= n:
            break
        pos += 1
    if len(fields) != ncols:
        return None
    return Some(fields)

def tokenize(q: str) -> list[Token] throws QErr:
    """Split a query into tokens.

    q: the query.
    returns: the tokens.
    throws QErr: an unexpected character or unterminated string.
    """
    cs = list(q)
    n = len(cs)
    quote = char(39)
    var toks: list[Token] = []
    var i = 0
    while i < n:
        c = cs[i]
        if c == ' ':
            i += 1
            continue
        if is_alpha(c) or c == '_':
            var j = i
            while j < n and is_wordch(cs[j]):
                j += 1
            text = join_chars(cs[i:j])
            up = text.upper()
            kind = "kw" if is_keyword(up) else "word"
            toks.append(Token(kind, text, up, "", 0))
            i = j
            continue
        if is_digit(c) or (c == '-' and i + 1 < n and is_digit(cs[i + 1])):
            var j = i
            if c == '-':
                j += 1
            while j < n and is_digit(cs[j]):
                j += 1
            text = join_chars(cs[i:j])
            toks.append(Token("int", text, text, "", parse_num(text)))
            i = j
            continue
        if c == quote:
            var j = i + 1
            var val = ""
            var closed = false
            while j < n:
                if cs[j] == quote:
                    if j + 1 < n and cs[j + 1] == quote:
                        val += str(quote)
                        j += 2
                    else:
                        closed = true
                        j += 1
                        break
                else:
                    val += str(cs[j])
                    j += 1
            if not closed:
                raise QErr("error: unterminated string")
            text = join_chars(cs[i:j])
            toks.append(Token("str", text, text, val, 0))
            i = j
            continue
        if i + 1 < n:
            two = str(c) + str(cs[i + 1])
            if two in ["<=", ">=", "!="]:
                toks.append(Token("sym", two, two, "", 0))
                i += 2
                continue
        one = str(c)
        if "=<>(),*".contains(one):
            toks.append(Token("sym", one, one, "", 0))
            i += 1
            continue
        raise QErr(f"error: unexpected character {c}")
    return toks

def at_kw(p: Parser, name: str) -> bool:
    """Whether the current token is a keyword.

    p: the parser.
    name: uppercase keyword.
    returns: true when it is.
    """
    if p.pos >= len(p.toks):
        return false
    return p.toks[p.pos].kind == "kw" and p.toks[p.pos].up == name

def at_sym(p: Parser, s: str) -> bool:
    """Whether the current token is a symbol.

    p: the parser.
    s: the symbol.
    returns: true when it is.
    """
    if p.pos >= len(p.toks):
        return false
    return p.toks[p.pos].kind == "sym" and p.toks[p.pos].text == s

def tok_text(p: Parser) -> str:
    """The current token text.

    p: the parser.
    returns: the text or end.
    """
    if p.pos >= len(p.toks):
        return "end"
    return p.toks[p.pos].text

def expect_kw(p: var Parser, name: str) throws QErr:
    """Consume a keyword.

    p: the parser.
    name: the keyword.
    throws QErr: syntax error.
    """
    if at_kw(p, name):
        p.pos += 1
    else:
        raise QErr(f"error: syntax error at {tok_text(p)}")

def expect_sym(p: var Parser, s: str) throws QErr:
    """Consume a symbol.

    p: the parser.
    s: the symbol.
    throws QErr: syntax error.
    """
    if at_sym(p, s):
        p.pos += 1
    else:
        raise QErr(f"error: syntax error at {tok_text(p)}")

def parse_item(p: var Parser) -> Item throws QErr:
    """Parse an item.

    p: the parser.
    returns: the item.
    throws QErr: syntax error.
    """
    if p.pos < len(p.toks):
        kind = p.toks[p.pos].kind
        text = p.toks[p.pos].text
        up = p.toks[p.pos].up
        if kind == "word":
            at = p.pos
            p.pos += 1
            return Item("col", text, at, -1, false)
        if kind == "kw" and up in ["COUNT", "SUM", "MIN", "MAX", "AVG"]:
            ftok = p.pos
            p.pos += 1
            expect_sym(p, "(")
            if up == "COUNT":
                expect_sym(p, "*")
                expect_sym(p, ")")
                return Item(up, "*", -1, ftok, false)
            if p.pos < len(p.toks) and p.toks[p.pos].kind == "word":
                col = p.toks[p.pos].text
                ctok = p.pos
                p.pos += 1
                expect_sym(p, ")")
                return Item(up, col, ctok, ftok, false)
    raise QErr(f"error: syntax error at {tok_text(p)}")
    return Item("col", "", -1, -1, false)

def parse_operand(p: var Parser) -> Operand throws QErr:
    """Parse an operand.

    p: the parser.
    returns: the operand.
    throws QErr: syntax error.
    """
    if p.pos < len(p.toks):
        kind = p.toks[p.pos].kind
        at = p.pos
        if kind == "word":
            o = Operand("col", p.toks[at].text, 0, at)
            p.pos += 1
            return o
        if kind == "int":
            o = Operand("int", "", p.toks[at].ival, at)
            p.pos += 1
            return o
        if kind == "str":
            o = Operand("str", p.toks[at].val, 0, at)
            p.pos += 1
            return o
    raise QErr(f"error: syntax error at {tok_text(p)}")
    return Operand("none", "", 0, -1)

def blank_op() -> Operand:
    """A placeholder operand.

    returns: an empty operand.
    """
    return Operand("none", "", 0, -1)

def add_node(p: var Parser, nd: own Node) -> int:
    """Add a node.

    p: the parser.
    nd: the node.
    returns: its index.
    """
    p.nodes.append(move nd)
    return len(p.nodes) - 1

def parse_neg(p: var Parser) -> int throws QErr:
    """Parse a negation level.

    p: the parser.
    returns: the node index.
    throws QErr: syntax error.
    """
    if at_kw(p, "NOT"):
        p.pos += 1
        c = parse_neg(p)
        return add_node(p, Node("not", c, -1, "", -1, blank_op(), blank_op()))
    if at_sym(p, "("):
        p.pos += 1
        c = parse_cond(p)
        expect_sym(p, ")")
        return c
    lo = parse_operand(p)
    optok = p.pos
    opt = tok_text(p)
    is_cmp = p.pos < len(p.toks) and p.toks[p.pos].kind == "sym" and opt in ["=", "!=", "<", "<=", ">", ">="]
    if not is_cmp:
        raise QErr(f"error: syntax error at {opt}")
    p.pos += 1
    ro = parse_operand(p)
    return add_node(p, Node("cmp", -1, -1, opt, optok, move lo, move ro))

def parse_conj(p: var Parser) -> int throws QErr:
    """Parse an AND chain.

    p: the parser.
    returns: the node index.
    throws QErr: syntax error.
    """
    var left = parse_neg(p)
    while at_kw(p, "AND"):
        p.pos += 1
        right = parse_neg(p)
        left = add_node(p, Node("and", left, right, "", -1, blank_op(), blank_op()))
    return left

def parse_cond(p: var Parser) -> int throws QErr:
    """Parse an OR chain.

    p: the parser.
    returns: the node index.
    throws QErr: syntax error.
    """
    var left = parse_conj(p)
    while at_kw(p, "OR"):
        p.pos += 1
        right = parse_conj(p)
        left = add_node(p, Node("or", left, right, "", -1, blank_op(), blank_op()))
    return left

def parse_body(p: var Parser) throws QErr:
    """Parse a whole query.

    p: the parser.
    throws QErr: syntax error.
    """
    expect_kw(p, "SELECT")
    while true:
        item = parse_item(p)
        p.sel.append(move item)
        if at_sym(p, ","):
            p.pos += 1
        else:
            break
    if at_kw(p, "WHERE"):
        p.pos += 1
        p.has_where = true
        p.root = parse_cond(p)
    if at_kw(p, "GROUP"):
        p.pos += 1
        expect_kw(p, "BY")
        if p.pos < len(p.toks) and p.toks[p.pos].kind == "word":
            p.group = p.toks[p.pos].text
            p.gtok = p.pos
            p.has_group = true
            p.pos += 1
        else:
            raise QErr(f"error: syntax error at {tok_text(p)}")
    if at_kw(p, "ORDER"):
        p.pos += 1
        expect_kw(p, "BY")
        while true:
            var key = parse_item(p)
            if at_kw(p, "ASC"):
                p.pos += 1
            elif at_kw(p, "DESC"):
                key.desc = true
                p.pos += 1
            p.okeys.append(move key)
            if at_sym(p, ","):
                p.pos += 1
            else:
                break
    if at_kw(p, "LIMIT"):
        p.pos += 1
        if p.pos >= len(p.toks) or p.toks[p.pos].kind != "int" or p.toks[p.pos].text[0] == '-':
            raise QErr(f"error: syntax error at {tok_text(p)}")
        p.limit = p.toks[p.pos].ival
        p.has_limit = true
        p.pos += 1
    if p.pos < len(p.toks):
        raise QErr(f"error: syntax error at {tok_text(p)}")

def parse_query(toks: own list[Token]) -> Parser throws QErr:
    """Parse the tokens.

    toks: the tokens.
    returns: the parsed query.
    throws QErr: syntax error.
    """
    var nodes: list[Node] = []
    var sel: list[Item] = []
    var okeys: list[Item] = []
    var p = Parser(move toks, 0, move nodes, move sel, move okeys, "", -1, false, false, -1, 0, false)
    parse_body(p)
    return p

def find_col(cols: list[Col], name: str) -> int:
    """Find a column.

    cols: the table.
    name: the name.
    returns: its index or -1.
    """
    for i in range(len(cols)):
        if cols[i].name == name:
            return i
    return -1

def is_agg(p: Parser) -> bool:
    """Whether the query is aggregated.

    p: the parser.
    returns: true when aggregated.
    """
    if p.has_group:
        return true
    for it in p.sel:
        if it.kind != "col":
            return true
    for it in p.okeys:
        if it.kind != "col":
            return true
    return false

def add_prob(ptoks: var list[int], pmsgs: var list[str], t: int, m: str):
    """Record a problem.

    ptoks: token indexes.
    pmsgs: messages.
    t: token index.
    m: message.
    """
    ptoks.append(t)
    pmsgs.append(m)

def check_item(it: Item, p: Parser, cols: list[Col], agg: bool, ptoks: var list[int], pmsgs: var list[str]):
    """Check an item for problems.

    it: the item.
    p: the query.
    cols: the table.
    agg: whether aggregated.
    ptoks: token indexes.
    pmsgs: messages.
    """
    if it.kind == "col":
        ci = find_col(cols, it.col)
        if ci < 0:
            add_prob(ptoks, pmsgs, it.tok, f"error: unknown column {it.col}")
        elif agg and not (p.has_group and it.col == p.group):
            add_prob(ptoks, pmsgs, it.tok, f"error: column {it.col} is not grouped")
    elif it.col != "*":
        ci = find_col(cols, it.col)
        if ci < 0:
            add_prob(ptoks, pmsgs, it.tok, f"error: unknown column {it.col}")
        elif (it.kind == "SUM" or it.kind == "AVG") and not cols[ci].is_int:
            add_prob(ptoks, pmsgs, it.ftok, f"error: cannot {it.kind} text column {it.col}")

def operand_type(cols: list[Col], o: Operand) -> str:
    """The type of an operand.

    cols: the table.
    o: the operand.
    returns: integer, text or empty when unknown.
    """
    if o.kind == "int":
        return "integer"
    if o.kind == "str":
        return "text"
    ci = find_col(cols, o.text)
    if ci < 0:
        return ""
    if cols[ci].is_int:
        return "integer"
    return "text"

def check_query(p: Parser, cols: list[Col]) -> str:
    """Find the leftmost problem.

    p: the query.
    cols: the table.
    returns: the error message, or empty.
    """
    var ptoks: list[int] = []
    var pmsgs: list[str] = []
    agg = is_agg(p)
    for it in p.sel:
        check_item(it, p, cols, agg, ptoks, pmsgs)
    for it in p.okeys:
        check_item(it, p, cols, agg, ptoks, pmsgs)
    if p.has_group and find_col(cols, p.group) < 0:
        add_prob(ptoks, pmsgs, p.gtok, f"error: unknown column {p.group}")
    for nd in p.nodes:
        if nd.kind == "cmp":
            if nd.lo.kind == "col" and find_col(cols, nd.lo.text) < 0:
                add_prob(ptoks, pmsgs, nd.lo.tok, f"error: unknown column {nd.lo.text}")
            if nd.ro.kind == "col" and find_col(cols, nd.ro.text) < 0:
                add_prob(ptoks, pmsgs, nd.ro.tok, f"error: unknown column {nd.ro.text}")
            lt = operand_type(cols, nd.lo)
            rt = operand_type(cols, nd.ro)
            if lt != "" and rt != "" and lt != rt:
                add_prob(ptoks, pmsgs, nd.optok, f"error: cannot compare {lt} and {rt}")
    if len(ptoks) == 0:
        return ""
    var bi = 0
    for i in range(len(ptoks)):
        if ptoks[i] < ptoks[bi]:
            bi = i
    return pmsgs[bi]

def op_is_int(cols: list[Col], o: Operand) -> bool:
    """Whether an operand is an integer.

    cols: the table.
    o: the operand.
    returns: true for integers.
    """
    if o.kind == "int":
        return true
    if o.kind == "col":
        return cols[find_col(cols, o.text)].is_int
    return false

def op_int(cols: list[Col], o: Operand, row: int) -> int:
    """An operand's integer value.

    cols: the table.
    o: the operand.
    row: the row.
    returns: the value.
    """
    if o.kind == "int":
        return o.ival
    return cols[find_col(cols, o.text)].ints[row]

def op_str(cols: list[Col], o: Operand, row: int) -> str:
    """An operand's text value.

    cols: the table.
    o: the operand.
    row: the row.
    returns: the value.
    """
    if o.kind == "str":
        return o.text
    return cols[find_col(cols, o.text)].strs[row]

def eval_node(nodes: list[Node], idx: int, cols: list[Col], row: int) -> bool:
    """Evaluate a condition on a row.

    nodes: the tree.
    idx: the node.
    cols: the table.
    row: the row.
    returns: whether it holds.
    """
    nd = nodes[idx]
    if nd.kind == "or":
        return eval_node(nodes, nd.a, cols, row) or eval_node(nodes, nd.b, cols, row)
    if nd.kind == "and":
        return eval_node(nodes, nd.a, cols, row) and eval_node(nodes, nd.b, cols, row)
    if nd.kind == "not":
        return not eval_node(nodes, nd.a, cols, row)
    var c = 0
    if op_is_int(cols, nd.lo):
        a = op_int(cols, nd.lo, row)
        b = op_int(cols, nd.ro, row)
        if a < b:
            c = -1
        elif a > b:
            c = 1
    else:
        a = op_str(cols, nd.lo, row)
        b = op_str(cols, nd.ro, row)
        if a < b:
            c = -1
        elif a > b:
            c = 1
    op = nd.op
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

def item_val(cols: list[Col], it: Item, rows: list[int]) -> Val:
    """Compute an item over a group of rows.

    cols: the table.
    it: the item.
    rows: the group's rows.
    returns: the value.
    """
    if it.kind == "col":
        ci = find_col(cols, it.col)
        row = rows[0]
        if cols[ci].is_int:
            return Val(0, cols[ci].ints[row], 1, "")
        return Val(1, 0, 1, cols[ci].strs[row])
    if it.kind == "COUNT":
        return Val(0, len(rows), 1, "")
    ci = find_col(cols, it.col)
    if it.kind == "SUM" or it.kind == "AVG":
        var t = 0
        for r in rows:
            t += cols[ci].ints[r]
        if it.kind == "SUM":
            return Val(0, t, 1, "")
        if len(rows) == 0:
            return Val(3, 0, 1, "")
        return Val(2, t, len(rows), "")
    if len(rows) == 0:
        return Val(3, 0, 1, "")
    want_min = it.kind == "MIN"
    if cols[ci].is_int:
        var best = cols[ci].ints[rows[0]]
        for r in rows:
            v = cols[ci].ints[r]
            if (want_min and v < best) or ((not want_min) and v > best):
                best = v
        return Val(0, best, 1, "")
    var bs = cols[ci].strs[rows[0]]
    for r in rows:
        v = cols[ci].strs[r]
        if (want_min and v < bs) or ((not want_min) and v > bs):
            bs = v
    return Val(1, 0, 1, bs)

def fdiv(a: int, b: int) -> int:
    """Floor division by a positive number.

    a: the dividend.
    b: the positive divisor.
    returns: the floor quotient.
    """
    var q = a / b
    if a % b < 0:
        q -= 1
    return q

def cmp_vals(a: Val, b: Val) -> int:
    """Compare two values of one kind.

    a: the first.
    b: the second.
    returns: -1, 0 or 1.
    """
    if a.kind == 0:
        if a.i < b.i:
            return -1
        if a.i > b.i:
            return 1
        return 0
    if a.kind == 1:
        if a.s < b.s:
            return -1
        if a.s > b.s:
            return 1
        return 0
    if a.kind == 2:
        q1 = fdiv(a.i, a.d)
        q2 = fdiv(b.i, b.d)
        if q1 != q2:
            return -1 if q1 < q2 else 1
        r1 = (a.i - q1 * a.d) * b.d
        r2 = (b.i - q2 * b.d) * a.d
        if r1 < r2:
            return -1
        if r1 > r2:
            return 1
    return 0

def cmp_rows(kv: list[list[Val]], a: int, b: int, descs: list[bool]) -> int:
    """Compare two result rows by the keys.

    kv: key values per row.
    a: first row.
    b: second row.
    descs: descending flags.
    returns: -1, 0 or 1.
    """
    for k in range(len(descs)):
        var c = cmp_vals(kv[a][k], kv[b][k])
        if descs[k]:
            c = -c
        if c != 0:
            return c
    return 0

def msort(idx: list[int], kv: list[list[Val]], descs: list[bool]) -> list[int]:
    """Stable merge sort of row indexes.

    idx: the indexes.
    kv: key values per row.
    descs: descending flags.
    returns: the sorted indexes.
    """
    n = len(idx)
    if n <= 1:
        return idx.clone()
    mid = n / 2
    left = msort(idx[0:mid], kv, descs)
    right = msort(idx[mid:n], kv, descs)
    var out: list[int] = []
    var i = 0
    var j = 0
    while i < len(left) and j < len(right):
        if cmp_rows(kv, right[j], left[i], descs) < 0:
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

def fmt_val(v: Val) -> str:
    """Render a value.

    v: the value.
    returns: its text.
    """
    if v.kind == 0:
        return str(v.i)
    if v.kind == 1:
        return v.s
    if v.kind == 3:
        return "NULL"
    a = abs(v.i)
    scaled = a * 100
    var q = scaled / v.d
    r = scaled % v.d
    if r * 2 >= v.d:
        q += 1
    sign = "-" if v.i < 0 and q != 0 else ""
    ip = q / 100
    fp = q % 100
    return f"{sign}{ip}.{fp:02d}"

def item_name(it: Item) -> str:
    """The header name of an item.

    it: the item.
    returns: its name.
    """
    if it.kind == "col":
        return it.col
    return f"{it.kind}({it.col})"

def run_query(p: Parser, cols: list[Col], nrows: int) -> list[str]:
    """Evaluate a checked query.

    p: the query.
    cols: the table.
    nrows: the row count.
    returns: the output lines.
    """
    var filtered: list[int] = []
    for r in range(nrows):
        if (not p.has_where) or eval_node(p.nodes, p.root, cols, r):
            filtered.append(r)
    agg = is_agg(p)
    var groups: list[list[int]] = []
    if not agg:
        for r in filtered:
            groups.append([r])
    elif p.has_group:
        gci = find_col(cols, p.group)
        var seen: dict[str, int] = {}
        for r in filtered:
            key = str(cols[gci].ints[r]) if cols[gci].is_int else cols[gci].strs[r]
            match seen.get(key):
                case Some(g):
                    groups[g].append(r)
                case None:
                    seen.set(key, len(groups))
                    groups.append([r])
    else:
        groups.append(filtered.clone())
    var vals: list[list[Val]] = []
    var kv: list[list[Val]] = []
    for g in groups:
        var rv: list[Val] = []
        for it in p.sel:
            rv.append(item_val(cols, it, g))
        vals.append(move rv)
        var kr: list[Val] = []
        for it in p.okeys:
            kr.append(item_val(cols, it, g))
        kv.append(move kr)
    var order = [i for i in range(len(groups))]
    if len(p.okeys) > 0:
        descs = [k.desc for k in p.okeys]
        order = msort(order, kv, descs)
    var n = len(order)
    if p.has_limit and p.limit < n:
        n = p.limit
    var lines: list[str] = []
    names = [item_name(it) for it in p.sel]
    lines.append(",".join(names))
    for i in range(n):
        g = order[i]
        parts = [fmt_val(v) for v in vals[g]]
        lines.append(",".join(parts))
    return lines

def exec_query(q: str, cols: list[Col], nrows: int) -> list[str] throws QErr:
    """Tokenize, parse, check and run a query.

    q: the query.
    cols: the table.
    nrows: the row count.
    returns: the output lines.
    throws QErr: any query error.
    """
    var toks = tokenize(q)
    p = parse_query(move toks)
    problem = check_query(p, cols)
    if problem != "":
        raise QErr(problem)
    return run_query(p, cols, nrows)

def header_ok(names: list[str]) -> bool:
    """Validate the header names.

    names: the names.
    returns: true when valid.
    """
    var seen: set[str] = set()
    for nm in names:
        if not valid_ident(nm):
            return false
        if is_keyword(nm.upper()):
            return false
        if nm in seen:
            return false
        seen.add(nm)
    return true

def main() throws IoError:
    """Read the table and run the queries.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) == 0:
        print("error: line 1: bad header")
        exit(2)
    names = lines[0].split(",")
    if not header_ok(names):
        print("error: line 1: bad header")
        exit(2)
    var sep = -1
    for i in range(1, len(lines)):
        if lines[i] == "---":
            sep = i
            break
    if sep < 0:
        print("error: missing separator")
        exit(2)
    ncols = len(names)
    var rows: list[list[str]] = []
    for i in range(1, sep):
        match parse_row(lines[i], ncols):
            case Some(r):
                rows.append(r)
            case None:
                print(f"error: line {i + 1}: bad row")
                exit(2)
    nrows = len(rows)
    var cols: list[Col] = []
    for j in range(ncols):
        var strs = [rows[i][j] for i in range(nrows)]
        is_int = all([valid_int(s) for s in strs])
        var ints: list[int] = []
        if is_int:
            ints = [parse_num(s) for s in strs]
        cols.append(Col(names[j], is_int, move ints, move strs))
    var first = true
    var any_err = false
    for i in range(sep + 1, len(lines)):
        q = lines[i]
        if blank(q):
            continue
        var result: list[str] = []
        try:
            result = exec_query(q, cols, nrows)
        except QErr as e:
            result = [e.message()]
        if len(result) == 1 and result[0].starts_with("error: "):
            any_err = true
        if not first:
            print("")
        first = false
        for l in result:
            print(l)
    if any_err:
        exit(1)
```