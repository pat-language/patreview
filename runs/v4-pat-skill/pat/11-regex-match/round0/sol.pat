"""Regular expressions with leftmost-longest matching via an NFA."""

ESC = "\\.[]()*+?|^$-"

class Re:
    """Pattern compiler state.

    p: the pattern.
    pos: scan position.
    err: error message, empty if none.
    col: error column.
    kind: node kinds (0 char, 1 any, 2 class, 3 eps/split, 4 bol, 5 eol, 6 match).
    arg: node argument.
    o1: first successor.
    o2: second successor.
    cneg: class negation flags.
    rlo: range lows.
    rhi: range highs.
    rcls: range owner class.
    """
    p: str
    pos: int
    err: str
    col: int
    kind: list[int]
    arg: list[int]
    o1: list[int]
    o2: list[int]
    cneg: list[bool]
    rlo: list[int]
    rhi: list[int]
    rcls: list[int]

    def fail(var self, c: int, msg: str):
        """Record the first error.

        c: column.
        msg: message.
        """
        if self.err == "":
            self.err = msg
            self.col = c

    def node(var self, k: int, a: int, x: int, y: int) -> int:
        """Add a node.

        k: kind.
        a: argument.
        x: first successor.
        y: second successor.
        returns: its index.
        """
        self.kind.append(k)
        self.arg.append(a)
        self.o1.append(x)
        self.o2.append(y)
        return len(self.kind) - 1

    def cc(var self, i: int) -> (int, int):
        """Read a class character at i.

        i: index.
        returns: code (-1 on error) and next index.
        """
        c = self.p[i]
        if c == '-':
            self.fail(i + 1, "bad class")
            return (-1, i)
        if c == '\\':
            if i + 1 >= len(self.p):
                self.fail(i + 1, "trailing backslash")
                return (-1, i)
            d = self.p[i + 1]
            if ESC.find(str(d)) < 0:
                self.fail(i + 1, "bad escape")
                return (-1, i)
            return (int(d), i + 2)
        return (int(c), i + 1)

    def parse_class(var self) -> (int, int):
        """Parse a class; pos is at the opening bracket.

        returns: fragment.
        """
        n = len(self.p)
        c0 = self.pos + 1
        var i = self.pos + 1
        ci = len(self.cneg)
        var neg = false
        if i < n and self.p[i] == '^':
            neg = true
            i += 1
        self.cneg.append(neg)
        var items = 0
        while true:
            if i >= n:
                self.fail(c0, "unterminated class")
                return (0, 0)
            if self.p[i] == ']':
                if items == 0:
                    self.fail(c0, "empty class")
                    return (0, 0)
                i += 1
                break
            xs = i
            r = self.cc(i)
            if r[0] < 0:
                return (0, 0)
            x = r[0]
            i = r[1]
            var y = x
            if i < n and self.p[i] == '-':
                dash = i
                i += 1
                if i >= n:
                    self.fail(c0, "unterminated class")
                    return (0, 0)
                if self.p[i] == ']':
                    self.fail(dash + 1, "bad class")
                    return (0, 0)
                r2 = self.cc(i)
                if r2[0] < 0:
                    return (0, 0)
                y = r2[0]
                i = r2[1]
                if y < x:
                    self.fail(xs + 1, "bad range")
                    return (0, 0)
            self.rlo.append(x)
            self.rhi.append(y)
            self.rcls.append(ci)
            items += 1
        self.pos = i
        e = self.node(3, 0, -1, -1)
        s = self.node(2, ci, e, -1)
        return (s, e)

    def parse_branch(var self, depth: int) -> (int, int):
        """Parse a branch.

        depth: group depth.
        returns: fragment.
        """
        n = len(self.p)
        var have = false
        var fs = 0
        var fe = 0
        while self.pos < n and self.err == "":
            c = self.p[self.pos]
            if c == '|':
                break
            if c == ')':
                if depth > 0:
                    break
                self.fail(self.pos + 1, "unmatched )")
                break
            var a = 0
            var b = 0
            var quant = true
            if c == '*' or c == '+' or c == '?':
                self.fail(self.pos + 1, "nothing to repeat")
                break
            elif c == '^' or c == '$':
                e = self.node(3, 0, -1, -1)
                a = self.node(4 if c == '^' else 5, 0, e, -1)
                b = e
                self.pos += 1
                quant = false
            elif c == '(':
                col = self.pos + 1
                self.pos += 1
                g = self.parse_alt(depth + 1)
                if self.err != "":
                    break
                if self.pos >= n:
                    self.fail(col, "unmatched (")
                    break
                self.pos += 1
                a = g[0]
                b = g[1]
            elif c == '[':
                g = self.parse_class()
                if self.err != "":
                    break
                a = g[0]
                b = g[1]
            else:
                e = self.node(3, 0, -1, -1)
                if c == '\\':
                    if self.pos + 1 >= n:
                        self.fail(self.pos + 1, "trailing backslash")
                        break
                    d = self.p[self.pos + 1]
                    if ESC.find(str(d)) < 0:
                        self.fail(self.pos + 1, "bad escape")
                        break
                    a = self.node(0, int(d), e, -1)
                    self.pos += 2
                elif c == '.':
                    a = self.node(1, 0, e, -1)
                    self.pos += 1
                else:
                    a = self.node(0, int(c), e, -1)
                    self.pos += 1
                b = e
            if quant and self.pos < n:
                q = self.p[self.pos]
                if q == '*' or q == '+' or q == '?':
                    self.pos += 1
                    e = self.node(3, 0, -1, -1)
                    if q == '*':
                        s = self.node(3, 0, a, e)
                        self.o1[b] = s
                        a = s
                    elif q == '+':
                        s = self.node(3, 0, a, e)
                        self.o1[b] = s
                    else:
                        s = self.node(3, 0, a, e)
                        self.o1[b] = e
                        a = s
                    b = e
            if not have:
                fs = a
                fe = b
                have = true
            else:
                self.o1[fe] = a
                fe = b
        if not have:
            z = self.node(3, 0, -1, -1)
            return (z, z)
        return (fs, fe)

    def parse_alt(var self, depth: int) -> (int, int):
        """Parse alternatives.

        depth: group depth.
        returns: fragment.
        """
        var cur = self.parse_branch(depth)
        while self.err == "" and self.pos < len(self.p) and self.p[self.pos] == '|':
            self.pos += 1
            nx = self.parse_branch(depth)
            e = self.node(3, 0, -1, -1)
            s = self.node(3, 0, cur[0], nx[0])
            self.o1[cur[1]] = e
            self.o1[nx[1]] = e
            cur = (s, e)
        return cur

    def matches(self, nd: int, ch: int) -> bool:
        """Does a consuming node accept a character.

        nd: node.
        ch: character code.
        returns: yes or no.
        """
        k = self.kind[nd]
        if k == 0:
            return self.arg[nd] == ch
        if k == 1:
            return true
        ci = self.arg[nd]
        var hit = false
        for i in range(len(self.rlo)):
            if self.rcls[i] == ci and ch >= self.rlo[i] and ch <= self.rhi[i]:
                hit = true
                break
        return hit != self.cneg[ci]

def closure(re: Re, start: int, pos: int, total: int, mark: var list[int], stamp: int) -> list[int]:
    """Epsilon closure from one node.

    re: the automaton.
    start: node.
    pos: subject position.
    total: subject length.
    mark: visit stamps.
    stamp: current stamp.
    returns: consuming and match nodes reached.
    """
    var out: list[int] = []
    var stack = [start]
    while len(stack) > 0:
        nd = stack.pop().unwrap()
        if mark[nd] == stamp:
            continue
        mark[nd] = stamp
        k = re.kind[nd]
        if k == 3:
            if re.o1[nd] >= 0:
                stack.append(re.o1[nd])
            if re.o2[nd] >= 0:
                stack.append(re.o2[nd])
        elif k == 4:
            if pos == 0:
                stack.append(re.o1[nd])
        elif k == 5:
            if pos == total:
                stack.append(re.o1[nd])
        else:
            out.append(nd)
    return out

def main() throws IoError:
    """Read patterns and subjects, print matches."""
    lines = open("/dev/stdin", "r")?.lines()?
    var bad = false
    var ok = false
    var re = Re("", 0, "", 0, [], [], [], [], [], [], [], [])
    var accept = 0
    var start = 0
    for line in lines:
        if len(line) >= 2 and line[0] == '/':
            print(line)
            re = Re(line[1:len(line) - 1], 0, "", 0, [], [], [], [], [], [], [], [])
            f = re.parse_alt(0)
            if re.err == "" and re.pos < len(re.p):
                re.fail(re.pos + 1, "unmatched )")
            if re.err != "":
                print(f"error: column {re.col}: {re.err}")
                bad = true
                ok = false
            else:
                accept = re.node(6, 0, -1, -1)
                re.o1[f[1]] = accept
                start = f[0]
                ok = true
            continue
        if not ok:
            continue
        total = len(line)
        codes = [int(c) for c in line]
        var mark = [0 for _ in range(len(re.kind))]
        var stamp = 0
        var found = false
        for st in range(total + 1):
            stamp += 1
            var cur = closure(re, start, st, total, mark, stamp)
            var best = -1
            var pos = st
            while true:
                for nd in cur:
                    if nd == accept:
                        best = pos
                if pos >= total or len(cur) == 0:
                    break
                stamp += 1
                var nxt: list[int] = []
                for nd in cur:
                    if nd != accept and re.matches(nd, codes[pos]):
                        nxt.extend(closure(re, re.o1[nd], pos + 1, total, mark, stamp))
                cur = nxt.clone()
                pos += 1
            if best >= 0:
                print(f"{st} {best} [{line[st:best]}]")
                found = true
                break
        if not found:
            print("no match")
    if bad:
        exit(1)
