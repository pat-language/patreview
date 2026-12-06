```pat
"""Regular expressions with leftmost-longest matching."""

class Node:
    """A regex syntax node.

    kind: 0 literal, 1 any, 2 class, 3 bol, 4 eol, 5 star, 6 plus, 7 opt, 8 concat, 9 alt, 10 empty.
    ch: the literal code.
    neg: class negation.
    kids: child node ids.
    rng: class range pairs.
    """
    kind: int
    ch: int
    neg: bool
    kids: list[int]
    rng: list[int]

class Parser:
    """A pattern parser.

    p: pattern character codes.
    pos: current index.
    nodes: all nodes.
    err_col: error column, 0 if none.
    err_msg: error message.
    """
    p: list[int]
    pos: int
    nodes: list[Node]
    err_col: int
    err_msg: str

    def fail(var self, col: int, msg: str):
        """Record the first error.

        col: the column.
        msg: the message.
        """
        if self.err_col == 0:
            self.err_col = col
            self.err_msg = msg

    def add_node(var self, kind: int, ch: int) -> int:
        """Add a node.

        kind: node kind.
        ch: literal code.
        returns: the node id.
        """
        self.nodes.append(Node(kind, ch, false, [], []))
        return len(self.nodes) - 1

    def read_cc(var self) -> int:
        """Read one class character.

        returns: its code, or -1 after an error.
        """
        n = len(self.p)
        c = self.p[self.pos]
        if c == 45:
            self.fail(self.pos + 1, "bad class")
            return -1
        if c == 92:
            if self.pos + 1 >= n:
                self.fail(self.pos + 1, "trailing backslash")
                return -1
            d = self.p[self.pos + 1]
            if not is_esc(d):
                self.fail(self.pos + 1, "bad escape")
                return -1
            self.pos += 2
            return d
        self.pos += 1
        return c

    def parse_class(var self) -> int:
        """Parse a class starting at the bracket.

        returns: the node id.
        """
        n = len(self.p)
        col0 = self.pos + 1
        self.pos += 1
        var neg = false
        if self.pos < n and self.p[self.pos] == 94:
            neg = true
            self.pos += 1
        var count = 0
        var rng: list[int] = []
        while true:
            if self.pos >= n:
                self.fail(col0, "unterminated class")
                return 0
            c = self.p[self.pos]
            if c == 93:
                if count == 0:
                    self.fail(col0, "empty class")
                    return 0
                self.pos += 1
                break
            xcol = self.pos + 1
            x = self.read_cc()
            if x < 0:
                return 0
            var y = x
            if self.pos < n and self.p[self.pos] == 45:
                dcol = self.pos + 1
                self.pos += 1
                if self.pos >= n:
                    self.fail(col0, "unterminated class")
                    return 0
                if self.p[self.pos] == 93:
                    self.fail(dcol, "bad class")
                    return 0
                y = self.read_cc()
                if y < 0:
                    return 0
                if y < x:
                    self.fail(xcol, "bad range")
                    return 0
            rng.append(x)
            rng.append(y)
            count += 1
        id = self.add_node(2, 0)
        self.nodes[id].neg = neg
        self.nodes[id].rng.extend(move rng)
        return id

    def parse_branch(var self) -> int:
        """Parse a branch.

        returns: the node id.
        """
        n = len(self.p)
        var items: list[int] = []
        var lastok = false
        while self.pos < n:
            c = self.p[self.pos]
            if c == 124 or c == 41:
                break
            if c == 42 or c == 43 or c == 63:
                if not lastok:
                    self.fail(self.pos + 1, "nothing to repeat")
                    return 0
                kind = 5 if c == 42 else (6 if c == 43 else 7)
                child = items[len(items) - 1]
                id = self.add_node(kind, 0)
                self.nodes[id].kids.append(child)
                items[len(items) - 1] = id
                self.pos += 1
                lastok = false
            elif c == 94:
                items.append(self.add_node(3, 0))
                self.pos += 1
                lastok = false
            elif c == 36:
                items.append(self.add_node(4, 0))
                self.pos += 1
                lastok = false
            elif c == 40:
                col = self.pos + 1
                self.pos += 1
                inner = self.parse_alt(col, true)
                if self.err_col > 0:
                    return 0
                self.pos += 1
                items.append(inner)
                lastok = true
            elif c == 91:
                id = self.parse_class()
                if self.err_col > 0:
                    return 0
                items.append(id)
                lastok = true
            elif c == 92:
                if self.pos + 1 >= n:
                    self.fail(self.pos + 1, "trailing backslash")
                    return 0
                d = self.p[self.pos + 1]
                if not is_esc(d):
                    self.fail(self.pos + 1, "bad escape")
                    return 0
                items.append(self.add_node(0, d))
                self.pos += 2
                lastok = true
            elif c == 46:
                items.append(self.add_node(1, 0))
                self.pos += 1
                lastok = true
            else:
                items.append(self.add_node(0, c))
                self.pos += 1
                lastok = true
        if len(items) == 0:
            return self.add_node(10, 0)
        if len(items) == 1:
            return items[0]
        id = self.add_node(8, 0)
        for it in items:
            self.nodes[id].kids.append(it)
        return id

    def parse_alt(var self, open_col: int, ingroup: bool) -> int:
        """Parse alternatives.

        open_col: column of the enclosing parenthesis.
        ingroup: whether inside a group.
        returns: the node id.
        """
        n = len(self.p)
        var branches: list[int] = []
        while true:
            b = self.parse_branch()
            if self.err_col > 0:
                return 0
            branches.append(b)
            if self.pos < n and self.p[self.pos] == 124:
                self.pos += 1
            else:
                break
        if self.pos >= n:
            if ingroup:
                self.fail(open_col, "unmatched (")
                return 0
        else:
            if not ingroup:
                self.fail(self.pos + 1, "unmatched )")
                return 0
        if len(branches) == 1:
            return branches[0]
        id = self.add_node(9, 0)
        for b in branches:
            self.nodes[id].kids.append(b)
        return id

def is_esc(code: int) -> bool:
    """Whether a code is escapable.

    code: the character code.
    returns: true if escapable.
    """
    esc = [92, 46, 91, 93, 40, 41, 42, 43, 63, 124, 94, 36, 45]
    return esc.contains(code)

def make_parser(codes: list[int]) -> Parser:
    """Build a parser.

    codes: pattern codes.
    returns: the parser.
    """
    return Parser(codes.clone(), 0, [], 0, "")

def run(nodes: list[Node], s: list[int], id: int, cur: list[bool]) -> list[bool]:
    """Compute the end positions reachable.

    nodes: the syntax nodes.
    s: subject codes.
    id: the node to run.
    cur: the possible start positions.
    returns: the possible end positions.
    """
    L = len(s)
    var out = [false for _ in range(L + 1)]
    kind = nodes[id].kind
    if kind == 0:
        ch = nodes[id].ch
        for i in range(L):
            if cur[i] and s[i] == ch:
                out[i + 1] = true
    elif kind == 1:
        for i in range(L):
            if cur[i]:
                out[i + 1] = true
    elif kind == 2:
        for i in range(L):
            if cur[i]:
                var m = false
                rng = nodes[id].rng
                for j in range(0, len(rng), 2):
                    if s[i] >= rng[j] and s[i] <= rng[j + 1]:
                        m = true
                if m != nodes[id].neg:
                    out[i + 1] = true
    elif kind == 3:
        out[0] = cur[0]
    elif kind == 4:
        out[L] = cur[L]
    elif kind == 10:
        for i in range(L + 1):
            out[i] = cur[i]
    elif kind == 8:
        var c = cur.clone()
        for k in nodes[id].kids:
            c = run(nodes, s, k, c)
        return c
    elif kind == 9:
        for k in nodes[id].kids:
            r = run(nodes, s, k, cur)
            for i in range(L + 1):
                if r[i]:
                    out[i] = true
    elif kind == 7:
        out = run(nodes, s, nodes[id].kids[0], cur)
        for i in range(L + 1):
            if cur[i]:
                out[i] = true
    else:
        child = nodes[id].kids[0]
        var acc = cur.clone()
        if kind == 6:
            acc = run(nodes, s, child, cur)
        var frontier = acc.clone()
        while true:
            r = run(nodes, s, child, frontier)
            var nf = [false for _ in range(L + 1)]
            var any_new = false
            for i in range(L + 1):
                if r[i] and not acc[i]:
                    nf[i] = true
                    acc[i] = true
                    any_new = true
            if not any_new:
                break
            frontier = nf.clone()
        return acc
    return out

def main() throws IoError:
    """Read patterns and subjects, print matches."""
    lines = open("/dev/stdin", "r")?.lines()?
    var parser = make_parser([])
    var root = 0
    var ok = false
    var anyerr = false
    for line in lines:
        if len(line) > 0 and line[0] == '/':
            print(line)
            var codes: list[int] = []
            sub = line[1:len(line) - 1]
            for c in sub:
                codes.append(int(c))
            parser = make_parser(codes)
            root = parser.parse_alt(0, false)
            if parser.err_col > 0:
                ok = false
                anyerr = true
                ec = parser.err_col
                em = parser.err_msg
                print(f"error: column {ec}: {em}")
            else:
                ok = true
        elif ok:
            var s: list[int] = []
            for c in line:
                s.append(int(c))
            L = len(s)
            var found = false
            var start = 0
            while start <= L and not found:
                var cur = [false for _ in range(L + 1)]
                cur[start] = true
                r = run(parser.nodes, s, root, cur)
                var best = -1
                for e in range(start, L + 1):
                    if r[e]:
                        best = e
                if best >= 0:
                    found = true
                    text = line[start:best]
                    print(f"{start} {best} [{text}]")
                start += 1
            if not found:
                print("no match")
    if anyerr:
        exit(1)
```