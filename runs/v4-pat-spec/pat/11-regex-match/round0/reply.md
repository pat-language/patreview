```pat
"""Leftmost-longest regular expression matcher (Thompson NFA simulation)."""

class Parser:
    """Pattern parser, NFA builder and matcher.

    p: the pattern's character codes.
    pos: the scan position.
    err_col: the error column, 0 for none.
    err_msg: the error message.
    kind: the kind of each NFA state.
    o1: the first out edge of each state.
    o2: the second out edge of each state.
    a: the argument of each state.
    cneg: whether each class is negated.
    cstart: each class's first item.
    cend: each class's end item.
    lo: the low end of each class item.
    hi: the high end of each class item.
    fs: the start of the last fragment.
    fe: the end of the last fragment.
    ms: the match state.
    start: the start state.
    rs: the last match start.
    re: the last match end.
    """
    p: list[int]
    pos: int = 0
    err_col: int = 0
    err_msg: str = ""
    kind: list[int] = []
    o1: list[int] = []
    o2: list[int] = []
    a: list[int] = []
    cneg: list[int] = []
    cstart: list[int] = []
    cend: list[int] = []
    lo: list[int] = []
    hi: list[int] = []
    fs: int = 0
    fe: int = 0
    ms: int = 0
    start: int = 0
    rs: int = -1
    re: int = -1

    def new_state(var self, k: int, x: int) -> int:
        """Add a state.

        k: its kind.
        x: its argument.
        returns: its index.
        """
        self.kind.append(k)
        self.o1.append(-1)
        self.o2.append(-1)
        self.a.append(x)
        return len(self.kind) - 1

    def fail(var self, col: int, msg: str):
        """Record the first error.

        col: the column.
        msg: the message.
        """
        if self.err_col == 0:
            self.err_col = col
            self.err_msg = msg

    def at(self, i: int) -> int:
        """The pattern code at a position.

        i: the position.
        returns: the code, -1 past the end.
        """
        if i < len(self.p):
            return self.p[i]
        return -1

    def single(var self, k: int, x: int):
        """Make a one-state fragment.

        k: the state kind.
        x: its argument.
        """
        var st = self.new_state(k, x)
        var en = self.new_state(7, 0)
        self.o1[st] = en
        self.fs = st
        self.fe = en

    def escape_code(var self) -> int:
        """Read an escape at the position.

        returns: the character code, -1 on error.
        """
        if self.pos + 1 >= len(self.p):
            self.fail(self.pos + 1, "trailing backslash")
            return -1
        var d = self.at(self.pos + 1)
        var ok = [92, 46, 91, 93, 40, 41, 42, 43, 63, 124, 94, 36, 45]
        if not (d in ok):
            self.fail(self.pos + 1, "bad escape")
            return -1
        self.pos += 2
        return d

    def class_char(var self) -> int:
        """Read a class character.

        returns: its code, -1 on error.
        """
        var c = self.at(self.pos)
        if c == 45:
            self.fail(self.pos + 1, "bad class")
            return -1
        if c == 92:
            return self.escape_code()
        self.pos += 1
        return c

    def parse_class(var self):
        """Parse a class at the position."""
        var col0 = self.pos + 1
        self.pos += 1
        var neg = 0
        if self.at(self.pos) == 94:
            neg = 1
            self.pos += 1
        var first = len(self.lo)
        while true:
            if self.pos >= len(self.p):
                self.fail(col0, "unterminated class")
                return
            var c = self.at(self.pos)
            if c == 93:
                if len(self.lo) == first:
                    self.fail(col0, "empty class")
                    return
                self.pos += 1
                break
            var xcol = self.pos + 1
            var x = self.class_char()
            if self.err_col > 0:
                return
            var y = x
            if self.at(self.pos) == 45:
                var dcol = self.pos + 1
                self.pos += 1
                if self.pos >= len(self.p):
                    self.fail(col0, "unterminated class")
                    return
                if self.at(self.pos) == 93:
                    self.fail(dcol, "bad class")
                    return
                y = self.class_char()
                if self.err_col > 0:
                    return
                if y < x:
                    self.fail(xcol, "bad range")
                    return
            self.lo.append(x)
            self.hi.append(y)
        self.cneg.append(neg)
        self.cstart.append(first)
        self.cend.append(len(self.lo))
        self.single(2, len(self.cneg) - 1)

    def atom(var self):
        """Parse an atom and its optional quantifier."""
        var c = self.at(self.pos)
        if c == 40:
            var col = self.pos + 1
            self.pos += 1
            self.parse_alt(col)
            if self.err_col > 0:
                return
            self.pos += 1
        elif c == 46:
            self.pos += 1
            self.single(1, 0)
        elif c == 91:
            self.parse_class()
            if self.err_col > 0:
                return
        elif c == 92:
            var code = self.escape_code()
            if self.err_col > 0:
                return
            self.single(0, code)
        else:
            self.pos += 1
            self.single(0, c)
        var q = self.at(self.pos)
        if q == 42:
            self.pos += 1
            var sp = self.new_state(3, 0)
            var en = self.new_state(7, 0)
            self.o1[sp] = self.fs
            self.o2[sp] = en
            self.o1[self.fe] = sp
            self.fs = sp
            self.fe = en
        elif q == 43:
            self.pos += 1
            var en = self.new_state(7, 0)
            var sp = self.new_state(3, 0)
            self.o1[sp] = self.fs
            self.o2[sp] = en
            self.o1[self.fe] = sp
            self.fe = en
        elif q == 63:
            self.pos += 1
            var sp = self.new_state(3, 0)
            var en = self.new_state(7, 0)
            self.o1[sp] = self.fs
            self.o2[sp] = en
            self.o1[self.fe] = en
            self.fs = sp
            self.fe = en

    def branch(var self, open_col: int):
        """Parse a branch.

        open_col: the column of the open group, 0 at top level.
        """
        var s = self.new_state(7, 0)
        var e = s
        while true:
            var c = self.at(self.pos)
            if c == -1 or c == 124 or c == 41:
                break
            if c == 42 or c == 43 or c == 63:
                self.fail(self.pos + 1, "nothing to repeat")
                return
            if c == 94 or c == 36:
                var k = 4
                if c == 36:
                    k = 5
                var st = self.new_state(k, 0)
                var en = self.new_state(7, 0)
                self.o1[st] = en
                self.pos += 1
                self.fs = st
                self.fe = en
            else:
                self.atom()
                if self.err_col > 0:
                    return
            self.o1[e] = self.fs
            e = self.fe
        var c2 = self.at(self.pos)
        if c2 == 41 and open_col == 0:
            self.fail(self.pos + 1, "unmatched )")
            return
        if c2 == -1 and open_col > 0:
            self.fail(open_col, "unmatched (")
            return
        self.fs = s
        self.fe = e

    def parse_alt(var self, open_col: int):
        """Parse alternatives.

        open_col: the column of the open group, 0 at top level.
        """
        self.branch(open_col)
        if self.err_col > 0:
            return
        var s = self.fs
        var e = self.fe
        while self.at(self.pos) == 124:
            self.pos += 1
            self.branch(open_col)
            if self.err_col > 0:
                return
            var ns = self.new_state(3, 0)
            self.o1[ns] = s
            self.o2[ns] = self.fs
            var ne = self.new_state(7, 0)
            self.o1[e] = ne
            self.o1[self.fe] = ne
            s = ns
            e = ne
        self.fs = s
        self.fe = e

    def parse_top(var self):
        """Parse the whole pattern."""
        self.parse_alt(0)
        if self.err_col > 0:
            return
        self.ms = self.new_state(6, 0)
        self.o1[self.fe] = self.ms
        self.start = self.fs

    def add(self, cur: var list[bool], s: int, pos: int, n: int):
        """Add a state and its epsilon closure.

        cur: the state set.
        s: the state.
        pos: the subject position.
        n: the subject length.
        """
        if s < 0:
            return
        if cur[s]:
            return
        cur[s] = true
        var k = self.kind[s]
        if k == 3:
            self.add(cur, self.o1[s], pos, n)
            self.add(cur, self.o2[s], pos, n)
        elif k == 7:
            self.add(cur, self.o1[s], pos, n)
        elif k == 4:
            if pos == 0:
                self.add(cur, self.o1[s], pos, n)
        elif k == 5:
            if pos == n:
                self.add(cur, self.o1[s], pos, n)

    def in_class(self, ci: int, c: int) -> bool:
        """Whether a class matches a code.

        ci: the class.
        c: the code.
        returns: the answer.
        """
        var hit = false
        for j in range(self.cstart[ci], self.cend[ci]):
            if self.lo[j] <= c and c <= self.hi[j]:
                hit = true
        if self.cneg[ci] == 1:
            return not hit
        return hit

    def search(var self, subj: list[int]):
        """Find the leftmost-longest match, into rs and re.

        subj: the subject's codes.
        """
        var n = len(subj)
        var m = len(self.kind)
        self.rs = -1
        self.re = -1
        for st in range(n + 1):
            var cur = [false for i in range(m)]
            self.add(cur, self.start, st, n)
            var pos = st
            var best = -1
            while true:
                if cur[self.ms]:
                    best = pos
                if pos >= n:
                    break
                var c = subj[pos]
                var nxt = [false for i in range(m)]
                for s in range(m):
                    if cur[s]:
                        var k = self.kind[s]
                        var ok = false
                        if k == 0:
                            ok = self.a[s] == c
                        elif k == 1:
                            ok = true
                        elif k == 2:
                            ok = self.in_class(self.a[s], c)
                        if ok:
                            self.add(nxt, self.o1[s], pos + 1, n)
                for i in range(m):
                    cur[i] = nxt[i]
                pos += 1
            if best >= 0:
                self.rs = st
                self.re = best
                return

def main() -> int:
    """Read patterns and subjects from stdin and print the matches.

    returns: 1 if any pattern had an error, else 0.
    """
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    var nl = len(lines) - 1
    var par = Parser([])
    var bad = false
    var any_err = false
    for i in range(nl):
        var line = lines[i]
        var blen = line.byte_len()
        if blen > 0 and int(line.byte(0)) == 47:
            print(line)
            var codes: list[int] = []
            for j in range(1, blen - 1):
                codes.append(int(line.byte(j)))
            par = Parser(codes)
            par.parse_top()
            if par.err_col > 0:
                print(f"error: column {par.err_col}: {par.err_msg}")
                bad = true
                any_err = true
            else:
                bad = false
        elif not bad:
            var subj: list[int] = []
            for j in range(blen):
                subj.append(int(line.byte(j)))
            par.search(subj)
            if par.rs < 0:
                print("no match")
            else:
                var t = line.byte_slice(par.rs, par.re)
                print(f"{par.rs} {par.re} [{t}]")
    if any_err:
        return 1
    return 0
```