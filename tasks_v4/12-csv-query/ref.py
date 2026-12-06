import re
import sys
from fractions import Fraction
from functools import cmp_to_key

KEYWORDS = {"SELECT", "WHERE", "GROUP", "BY", "ORDER", "ASC", "DESC", "LIMIT", "AND", "OR", "NOT",
            "COUNT", "SUM", "MIN", "MAX", "AVG"}
AGGS = ("COUNT", "SUM", "MIN", "MAX", "AVG")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
INT = re.compile(r"-?[0-9]+")
TOKEN = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)|(-?[0-9]+)|(<=|>=|!=|[=<>(),*])")
CMPS = {"=": lambda c: c == 0, "!=": lambda c: c != 0, "<": lambda c: c < 0,
        "<=": lambda c: c <= 0, ">": lambda c: c > 0, ">=": lambda c: c >= 0}


class QueryError(Exception):
    pass


FIELD = re.compile(r'"((?:[^"]|"")*)"|([^,"]*)')
STRING = re.compile(r"'((?:[^']|'')*)'")


def parse_row(line):
    """CSV record -> list of values, or None if malformed."""
    fields, i = [], 0
    while True:
        m = FIELD.match(line, i)
        fields.append(m.group(2) if m.group(1) is None else m.group(1).replace('""', '"'))
        i = m.end()
        if i == len(line):
            return fields
        if line[i] != ",":
            return None
        i += 1


def tokenize(q):
    """Tokens: (kind, text, value); kind is "kw", "id", "int", "str", "sym" or "end"."""
    toks, i = [], 0
    while i < len(q):
        if q[i] == " ":
            i += 1
            continue
        if q[i] == "'":
            m = STRING.match(q, i)
            if not m:
                raise QueryError("unterminated string")
            toks.append(("str", m.group(0), m.group(1).replace("''", "'")))
            i = m.end()
            continue
        m = TOKEN.match(q, i)
        if not m:
            raise QueryError(f"unexpected character {q[i]}")
        t = m.group(0)
        if m.group(1):
            toks.append(("kw", t, t.upper()) if t.upper() in KEYWORDS else ("id", t, t))
        elif m.group(2):
            toks.append(("int", t, int(t)))
        else:
            toks.append(("sym", t, t))
        i = m.end()
    toks.append(("end", "end", None))
    return toks


class Parser:
    def __init__(self, toks):
        self.toks, self.pos = toks, 0

    def peek(self):
        return self.toks[self.pos]

    def fail(self):
        raise QueryError(f"syntax error at {self.peek()[1]}")

    def accept(self, kind, value=None):
        k, _, v = self.peek()
        if k == kind and (value is None or v == value):
            self.pos += 1
            return True
        return False

    def expect(self, kind, value=None):
        if not self.accept(kind, value):
            self.fail()
        return self.pos - 1  # index of the consumed token

    def column(self):
        return ("col", self.toks[self.expect("id")][2], self.pos - 1)

    def item(self):
        k, _, v = self.peek()
        if k == "kw" and v in AGGS:
            at = self.expect("kw")
            self.expect("sym", "(")
            if v == "COUNT":
                self.expect("sym", "*")
                arg = None
            else:
                arg = self.column()
            self.expect("sym", ")")
            return ("agg", v, arg, at)
        return self.column()

    def query(self):
        self.expect("kw", "SELECT")
        q = {"items": [self.item()], "where": None, "group": None, "order": [], "limit": None}
        while self.accept("sym", ","):
            q["items"].append(self.item())
        if self.accept("kw", "WHERE"):
            q["where"] = self.cond()
        if self.accept("kw", "GROUP"):
            self.expect("kw", "BY")
            q["group"] = self.column()
        if self.accept("kw", "ORDER"):
            self.expect("kw", "BY")
            while True:
                it = self.item()
                desc = self.accept("kw", "DESC")
                if not desc:
                    self.accept("kw", "ASC")
                q["order"].append((it, desc))
                if not self.accept("sym", ","):
                    break
        if self.accept("kw", "LIMIT"):
            k, text, v = self.peek()
            if k != "int" or text.startswith("-"):
                self.fail()
            self.pos += 1
            q["limit"] = v
        if self.peek()[0] != "end":
            self.fail()
        return q

    def cond(self):
        e = self.conj()
        while self.accept("kw", "OR"):
            e = ("or", e, self.conj())
        return e

    def conj(self):
        e = self.neg()
        while self.accept("kw", "AND"):
            e = ("and", e, self.neg())
        return e

    def neg(self):
        if self.accept("kw", "NOT"):
            return ("not", self.neg())
        if self.accept("sym", "("):
            e = self.cond()
            self.expect("sym", ")")
            return e
        a = self.operand()
        if self.peek()[0] != "sym" or self.peek()[2] not in CMPS:
            self.fail()
        at = self.pos
        self.pos += 1
        return ("cmp", self.toks[at][2], a, self.operand(), at)

    def operand(self):
        k, _, v = self.peek()
        if k == "id":
            return self.column()
        if k in ("int", "str"):
            self.pos += 1
            return ("lit", "integer" if k == "int" else "text", v)
        self.fail()


def walk_cond(c, f):
    if c[0] in ("or", "and"):
        walk_cond(c[1], f)
        walk_cond(c[2], f)
    elif c[0] == "not":
        walk_cond(c[1], f)
    else:
        f(c)


def check(q, types):
    """Returns whether the query is aggregated; raises the leftmost semantic problem."""
    items = q["items"] + [it for it, _ in q["order"]]
    grouped = q["group"] is not None or any(it[0] == "agg" for it in items)
    cols, problems = [q["group"]], []
    for it in items:
        cols.append(it if it[0] == "col" else it[2])
        if it[0] == "agg" and it[1] in ("SUM", "AVG") and types.get(it[2][1]) == "text":
            problems.append((it[3], f"cannot {it[1]} text column {it[2][1]}"))
        if it[0] == "col" and it[1] in types and grouped and (q["group"] is None or it[1] != q["group"][1]):
            problems.append((it[2], f"column {it[1]} is not grouped"))

    def visit(c):
        cols.extend(o for o in c[2:4] if o[0] == "col")
        ta, tb = [o[1] if o[0] == "lit" else types.get(o[1]) for o in c[2:4]]
        if ta and tb and ta != tb:
            problems.append((c[4], f"cannot compare {ta} and {tb}"))
    if q["where"]:
        walk_cond(q["where"], visit)
    problems += [(c[2], f"unknown column {c[1]}") for c in cols if c and c[1] not in types]
    if problems:
        raise QueryError(min(problems)[1])
    return grouped


def compare(a, b):
    return (a > b) - (a < b)


def test(c, row):
    if c[0] == "or":
        return test(c[1], row) or test(c[2], row)
    if c[0] == "and":
        return test(c[1], row) and test(c[2], row)
    if c[0] == "not":
        return not test(c[1], row)
    a, b = [o[2] if o[0] == "lit" else row[o[1]] for o in c[2:4]]
    return CMPS[c[1]](compare(a, b))


def aggregate(it, rows):
    """Returns the exact value (int, str, Fraction for AVG, None for NULL)."""
    if it[1] == "COUNT":
        return len(rows)
    vals = [r[it[2][1]] for r in rows]
    if it[1] == "SUM":
        return sum(vals)
    if not vals:
        return None
    if it[1] == "AVG":
        return Fraction(sum(vals), len(vals))
    return min(vals) if it[1] == "MIN" else max(vals)


def fmt(v):
    if v is None:
        return "NULL"
    if isinstance(v, Fraction):
        n = abs(v) * 100
        cents = int(n) + (1 if n - int(n) >= Fraction(1, 2) else 0)
        return ("-" if v < 0 and cents else "") + f"{cents // 100}.{cents % 100:02d}"
    return str(v)


def name(it):
    if it[0] == "col":
        return it[1]
    return f"{it[1]}({'*' if it[2] is None else it[2][1]})"


def run(q, types, rows):
    grouped = check(q, types)
    rows = [r for r in rows if q["where"] is None or test(q["where"], r)]
    if grouped:
        if q["group"]:
            groups = {}
            for r in rows:
                groups.setdefault(r[q["group"][1]], []).append(r)
            sets = list(groups.values())
        else:
            sets = [rows]
        value = lambda it, s: aggregate(it, s) if it[0] == "agg" else s[0][it[1]]
    else:
        sets = [[r] for r in rows]
        value = lambda it, s: s[0][it[1]]
    keyed = [([value(it, s) for it in q["items"]], [value(it, s) for it, _ in q["order"]]) for s in sets]

    def cmp(x, y):
        for (_, desc), a, b in zip(q["order"], x[1], y[1]):
            c = compare(a, b)
            if c:
                return -c if desc else c
        return 0
    keyed.sort(key=cmp_to_key(cmp))
    if q["limit"] is not None:
        keyed = keyed[:q["limit"]]
    out = [",".join(name(it) for it in q["items"])]
    out += [",".join(fmt(v) for v in vals) for vals, _ in keyed]
    return out


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    header = lines[0].split(",") if lines else []
    if (not header or not all(IDENT.fullmatch(h) and h.upper() not in KEYWORDS for h in header)
            or len(set(header)) != len(header)):
        print("error: line 1: bad header")
        sys.exit(2)
    if "---" not in lines[1:]:
        print("error: missing separator")
        sys.exit(2)
    sep = lines.index("---", 1)
    raw = []
    for no in range(2, sep + 1):
        fields = parse_row(lines[no - 1])
        if fields is None or len(fields) != len(header):
            print(f"error: line {no}: bad row")
            sys.exit(2)
        raw.append(fields)
    types = {h: "integer" if all(INT.fullmatch(r[i]) for r in raw) else "text" for i, h in enumerate(header)}
    rows = [{h: int(r[i]) if types[h] == "integer" else r[i] for i, h in enumerate(header)} for r in raw]
    blocks, failed = [], False
    for q in lines[sep + 1:]:
        if not q.strip(" "):
            continue
        try:
            blocks.append(run(Parser(tokenize(q)).query(), types, rows))
        except QueryError as e:
            blocks.append([f"error: {e}"])
            failed = True
    print("\n\n".join("\n".join(b) for b in blocks))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
