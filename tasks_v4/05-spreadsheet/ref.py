import re
import sys

CELL = re.compile(r"[A-Z][1-9][0-9]?")
REFSHAPE = re.compile(r"[A-Z]+[0-9]+")
SET = re.compile(r" *([A-Z][1-9][0-9]?) *=(.*)")
FUNCS = ("SUM", "MIN", "MAX", "COUNT")


class ParseError(Exception):
    pass


TOKEN = re.compile(r" *(?:([0-9]+)|([A-Za-z][A-Za-z0-9]*)|([-+*/(),:]))")


def tokenize(text):
    toks, i = [], 0
    while text[i:].strip(" "):
        m = TOKEN.match(text, i)
        if not m:
            raise ParseError()
        if m.group(1):
            toks.append(("num", int(m.group(1))))
        elif m.group(2):
            toks.append(("word", m.group(2)))
        else:
            toks.append((m.group(3), m.group(3)))
        i = m.end()
    return toks


class Parser:
    """Recursive descent; trees: ("num", v) ("ref", name) ("neg", e) (op, a, b) ("call", f, args)."""

    def __init__(self, toks):
        self.toks, self.pos, self.refs = toks, 0, []

    def peek(self, k=0):
        i = self.pos + k
        return self.toks[i][0] if i < len(self.toks) else None

    def take(self, kind):
        if self.peek() != kind:
            raise ParseError()
        self.pos += 1
        return self.toks[self.pos - 1][1]

    def ref(self):
        name = self.take("word")
        if not REFSHAPE.fullmatch(name):
            raise ParseError()
        self.refs.append(name)
        return name

    def expr(self):
        e = self.term()
        while self.peek() in ("+", "-"):
            op = self.take(self.peek())
            e = (op, e, self.term())
        return e

    def term(self):
        e = self.unary()
        while self.peek() in ("*", "/"):
            op = self.take(self.peek())
            e = (op, e, self.unary())
        return e

    def unary(self):
        if self.peek() == "-":
            self.take("-")
            return ("neg", self.unary())
        return self.primary()

    def primary(self):
        k = self.peek()
        if k == "num":
            return ("num", self.take("num"))
        if k == "(":
            self.take("(")
            e = self.expr()
            self.take(")")
            return e
        if k == "word" and self.peek(1) == "(":
            name = self.take("word")
            if name not in FUNCS:
                raise ParseError()
            self.take("(")
            args = [self.arg()]
            while self.peek() == ",":
                self.take(",")
                args.append(self.arg())
            self.take(")")
            return ("call", name, args)
        if k == "word":
            return ("ref", self.ref())
        raise ParseError()

    def arg(self):
        if self.peek() == "word" and self.peek(1) == ":":
            a = self.ref()
            self.take(":")
            return ("range", a, self.ref())
        return self.expr()


def parse(text):
    """Returns (tree, error): error is "#PARSE", "#REF" or None."""
    try:
        p = Parser(tokenize(text))
        tree = p.expr()
        if p.peek() is not None:
            raise ParseError()
    except ParseError:
        return None, "#PARSE"
    if not all(CELL.fullmatch(r) for r in p.refs):
        return None, "#REF"
    return tree, None


def range_cells(a, b):
    c1, c2 = sorted((a[0], b[0]))
    r1, r2 = sorted((int(a[1:]), int(b[1:])))
    return [chr(c) + str(r) for r in range(r1, r2 + 1) for c in range(ord(c1), ord(c2) + 1)]


def deps(tree, out):
    kind = tree[0]
    if kind == "ref":
        out.append(tree[1])
    elif kind == "neg":
        deps(tree[1], out)
    elif kind == "call":
        for a in tree[2]:
            if a[0] == "range":
                out.extend(range_cells(a[1], a[2]))
            else:
                deps(a, out)
    elif kind != "num":
        deps(tree[1], out)
        deps(tree[2], out)
    return out


def tdiv(a, b):
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


class Sheet:
    def __init__(self):
        self.cells = {}  # name -> (tree, error, deps)

    def set(self, name, text):
        tree, err = parse(text)
        self.cells[name] = (tree, err, deps(tree, []) if tree else [])

    def reaches_cycle(self, name, state, flag):
        """DFS: flag[c] is True when c lies on a cycle or depends on one."""
        state[name] = "grey"
        bad = False
        for d in self.cells[name][2]:
            if d not in self.cells:
                continue
            if state.get(d) == "grey":
                bad = True
            elif state.get(d) is None:
                bad = self.reaches_cycle(d, state, flag) or bad
            else:
                bad = bad or flag[d]
        state[name] = "black"
        flag[name] = bad
        return bad

    def value(self, name, memo):
        if name not in self.cells:
            return 0
        if name not in memo:
            tree, err, _ = self.cells[name]
            memo[name] = err if err else self.eval(tree, memo)
        return memo[name]

    def eval(self, t, memo):
        kind = t[0]
        if kind == "num":
            return t[1]
        if kind == "ref":
            return self.value(t[1], memo)
        if kind == "neg":
            v = self.eval(t[1], memo)
            return v if isinstance(v, str) else -v
        if kind == "call":
            items = []
            for a in t[2]:
                if a[0] == "range":
                    items.extend(self.value(c, memo) for c in range_cells(a[1], a[2]) if c in self.cells)
                else:
                    items.append(self.eval(a, memo))
            for v in items:
                if isinstance(v, str):
                    return v
            f = t[1]
            if f == "SUM":
                return sum(items)
            if f == "COUNT":
                return len(items)
            if not items:
                return 0
            return min(items) if f == "MIN" else max(items)
        a, b = self.eval(t[1], memo), self.eval(t[2], memo)
        if isinstance(a, str):
            return a
        if isinstance(b, str):
            return b
        if kind == "/":
            return "#DIV0" if b == 0 else tdiv(a, b)
        return a + b if kind == "+" else a - b if kind == "-" else a * b

    def show(self, name, state, flag, memo):
        if name not in self.cells:
            return "empty"
        if name not in state:
            self.reaches_cycle(name, state, flag)
        if flag[name]:
            return "#CYCLE"
        return str(self.value(name, memo))


def main():
    sys.setrecursionlimit(100000)
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    sheet = Sheet()
    out, failed = [], False
    for no, line in enumerate(lines, 1):
        m = SET.fullmatch(line)
        if m:
            sheet.set(m.group(1), m.group(2))
            continue
        toks = line.split()
        if not toks:
            continue
        if len(toks) == 2 and toks[0] in ("print", "clear") and CELL.fullmatch(toks[1]):
            if toks[0] == "clear":
                sheet.cells.pop(toks[1], None)
            else:
                out.append(f"{toks[1]} {sheet.show(toks[1], {}, {}, {})}")
            continue
        out.append(f"line {no}: bad command")
        failed = True
    out.append("---")
    state, flag, memo = {}, {}, {}
    for r in range(1, 100):
        for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            name = c + str(r)
            if name in sheet.cells:
                out.append(f"{name} {sheet.show(name, state, flag, memo)}")
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
