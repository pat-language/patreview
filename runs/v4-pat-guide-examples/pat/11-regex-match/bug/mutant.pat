"""Regular expressions with leftmost-longest matching: parse each pattern into an NFA and simulate it."""

class PatError:
    """A pattern error.

    col: the column, from 1.
    msg: the description.
    """
    col: int
    msg: str

    @trait(Error)
    def message(self) -> str:
        """The report.

        returns: `column C: msg`.
        """
        return f"column {self.col}: {self.msg}"

class Parser:
    """A pattern parser that builds an NFA.

    pat: the pattern text.
    pos: the current index in the pattern.
    start: the NFA start state.
    kind: state kinds (0 char, 1 any, 2 class, 3 split, 4 eps, 5 bol, 6 eol, 7 match).
    a: the state argument (a char code or a class index).
    o1: the first out edge.
    o2: the second out edge.
    cneg: whether each class is negated.
    clo: the range lower bounds of each class.
    chi: the range upper bounds of each class.
    """
    pat: str
    pos: int
    start: int
    kind: list[int]
    a: list[int]
    o1: list[int]
    o2: list[int]
    cneg: list[bool]
    clo: list[list[int]]
    chi: list[list[int]]

    def new_state(var self, k: int, arg: int) -> int:
        """Add a state.

        k: its kind.
        arg: its argument.
        returns: its index.
        """
        self.kind.append(k)
        self.a.append(arg)
        self.o1.append(-1)
        self.o2.append(-1)
        return len(self.kind) - 1

    def simple(var self, k: int, arg: int) -> (int, int):
        """A one-state fragment followed by an end state.

        k: the kind.
        arg: the argument.
        returns: the fragment (start, end).
        """
        st = self.new_state(k, arg)
        en = self.new_state(4, 0)
        self.o1[st] = en
        return (st, en)

    def escape(var self) -> int throws PatError:
        """Read an escape at the current position.

        returns: the char code.
        throws PatError: trailing backslash or bad escape.
        """
        col = self.pos + 1
        if self.pos + 1 >= len(self.pat):
            raise PatError(col, "trailing backslash")
        nc = self.pat[self.pos + 1]
        esc = "\\.[]()*+?|^$-"
        if not esc.contains(str(nc)):
            raise PatError(col, "bad escape")
        self.pos += 2
        return int(nc)

    def class_char(var self) -> int throws PatError:
        """Read a class character.

        returns: its code.
        throws PatError: an unescaped dash or a bad escape.
        """
        c = self.pat[self.pos]
        if c == '-':
            raise PatError(self.pos + 1, "bad class")
        if c == '\\':
            return self.escape()
        self.pos += 1
        return int(c)

    def parse_class(var self) -> (int, int) throws PatError:
        """Parse a class starting at `[`.

        returns: the fragment.
        throws PatError: a malformed class.
        """
        col = self.pos + 1
        self.pos += 1
        var neg = false
        if self.pos < len(self.pat) and self.pat[self.pos] == '^':
            neg = true
            self.pos += 1
        var los: list[int] = []
        var his: list[int] = []
        while true:
            if self.pos >= len(self.pat):
                raise PatError(col, "unterminated class")
            if self.pat[self.pos] == ']':
                if len(los) == 0:
                    raise PatError(col, "empty class")
                self.pos += 1
                break
            xcol = self.pos + 1
            x = self.class_char()
            if self.pos < len(self.pat) and self.pat[self.pos] == '-':
                dcol = self.pos + 1
                self.pos += 1
                if self.pos >= len(self.pat):
                    raise PatError(col, "unterminated class")
                if self.pat[self.pos] == ']':
                    raise PatError(dcol, "bad class")
                y = self.class_char()
                if y < x:
                    raise PatError(xcol, "bad range")
                los.append(x)
                his.append(y)
            else:
                los.append(x)
                his.append(x)
        idx = len(self.cneg)
        self.cneg.append(neg)
        self.clo.append(move los)
        self.chi.append(move his)
        return self.simple(2, idx)

    def parse_atom(var self, depth: int) -> (int, int) throws PatError:
        """Parse one atom.

        depth: the group nesting depth.
        returns: the fragment.
        throws PatError: a malformed atom.
        """
        c = self.pat[self.pos]
        col = self.pos + 1
        if c == '(':
            self.pos += 1
            inner = self.parse_alt(depth + 1)
            if self.pos >= len(self.pat):
                raise PatError(col, "unmatched (")
            self.pos += 1
            return inner
        if c == '.':
            self.pos += 1
            return self.simple(1, 0)
        if c == '[':
            return self.parse_class()
        if c == '\\':
            code = self.escape()
            return self.simple(0, code)
        self.pos += 1
        return self.simple(0, int(c))

    def parse_branch(var self, depth: int) -> (int, int) throws PatError:
        """Parse a concatenation of pieces.

        depth: the group nesting depth.
        returns: the fragment.
        throws PatError: a malformed piece.
        """
        s0 = self.new_state(4, 0)
        var cur = (s0, s0)
        while self.pos < len(self.pat):
            c = self.pat[self.pos]
            col = self.pos + 1
            if c == '|':
                break
            if c == ')':
                if depth == 0:
                    raise PatError(col, "unmatched )")
                break
            if c == '*' or c == '+' or c == '?':
                raise PatError(col, "nothing to repeat")
            var piece = (0, 0)
            if c == '^' or c == '$':
                k = 5 if c == '^' else 6
                self.pos += 1
                piece = self.simple(k, 0)
            else:
                at = self.parse_atom(depth)
                piece = (at[0], at[1])
                if self.pos < len(self.pat):
                    q = self.pat[self.pos]
                    if q == '*' or q == '+' or q == '?':
                        self.pos += 1
                        sp = self.new_state(3, 0)
                        en = self.new_state(4, 0)
                        self.o1[sp] = at[0]
                        self.o2[sp] = en
                        if q == '*':
                            self.o1[at[1]] = sp
                            piece = (sp, en)
                        elif q == '+':
                            self.o1[at[1]] = sp
                            piece = (at[0], en)
                        else:
                            self.o1[at[1]] = en
                            piece = (sp, en)
            self.o1[cur[1]] = piece[0]
            cur = (cur[0], piece[1])
        return cur

    def parse_alt(var self, depth: int) -> (int, int) throws PatError:
        """Parse alternatives.

        depth: the group nesting depth.
        returns: the fragment.
        throws PatError: a malformed pattern.
        """
        var cur = self.parse_branch(depth)
        while self.pos < len(self.pat) and self.pat[self.pos] == '|':
            self.pos += 1
            nxt = self.parse_branch(depth)
            sp = self.new_state(3, 0)
            en = self.new_state(4, 0)
            self.o1[sp] = cur[0]
            self.o2[sp] = nxt[0]
            self.o1[cur[1]] = en
            self.o1[nxt[1]] = en
            cur = (sp, en)
        return cur

    def build(var self) throws PatError:
        """Parse the whole pattern.

        throws PatError: the first error met.
        """
        fr = self.parse_alt(0)
        m = self.new_state(7, 0)
        self.o1[fr[1]] = m
        self.start = fr[0]

    def closure(self, seeds: list[int], pos: int, n: int) -> list[int]:
        """Epsilon closure at a subject position.

        seeds: the starting states.
        pos: the subject position.
        n: the subject length.
        returns: the consuming and match states reached.
        """
        var seen = [false for _ in range(len(self.kind))]
        var out: list[int] = []
        var stack: list[int] = []
        for sd in seeds:
            stack.append(sd)
        while len(stack) > 0:
            st = stack.pop().unwrap()
            if seen[st]:
                continue
            seen[st] = true
            k = self.kind[st]
            if k == 3:
                stack.append(self.o1[st])
                stack.append(self.o2[st])
            elif k == 4:
                stack.append(self.o1[st])
            elif k == 5:
                if pos == 0:
                    stack.append(self.o1[st])
            elif k == 6:
                if pos == n:
                    stack.append(self.o1[st])
            else:
                out.append(st)
        return out

    def accepts(self, st: int, code: int) -> bool:
        """Whether a consuming state accepts a char.

        st: the state.
        code: the char code.
        returns: true when it matches.
        """
        k = self.kind[st]
        if k == 0:
            return self.a[st] == code
        if k == 1:
            return true
        if k == 2:
            idx = self.a[st]
            var hit = false
            for t in range(len(self.clo[idx])):
                if code >= self.clo[idx][t] and code <= self.chi[idx][t]:
                    hit = true
            if self.cneg[idx]:
                return not hit
            return hit
        return false

    def find(self, s: str) -> (int, int):
        """Find the leftmost-longest match.

        s: the subject.
        returns: (start, end), or (-1, -1).
        """
        n = len(s)
        codes = [int(c) for c in s]
        for i in range(n + 1):
            var cur = self.closure([self.start], i, n)
            var best = -1
            var j = i
            while true:
                for st in cur:
                    if self.kind[st] == 7 and best < 0:
                        best = j
                if j >= n or len(cur) == 0:
                    break
                var seeds: list[int] = []
                for st in cur:
                    if self.accepts(st, codes[j]):
                        seeds.append(self.o1[st])
                cur = self.closure(seeds, j + 1, n)
                j += 1
            if best >= 0:
                return (i, best)
        return (-1, -1)

def make_parser(text: str) -> Parser:
    """Create an empty parser.

    text: the pattern.
    returns: the parser.
    """
    return Parser(text, 0, 0, [], [], [], [], [], [], [])

def main() throws IoError:
    """Read patterns and subjects and print the matches.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var ps: list[Parser] = []
    var anyerr = false
    for line in lines:
        if line.starts_with("/"):
            print(line)
            ps.clear()
            text = line[1:len(line) - 1]
            var p = make_parser(text)
            try:
                p.build()
                ps.append(move p)
            except PatError as e:
                print("error: " + e.message())
                anyerr = true
        else:
            if len(ps) == 1:
                r = ps[0].find(line)
                if r[0] < 0:
                    print("no match")
                else:
                    sub = line[r[0]:r[1]]
                    print(f"{r[0]} {r[1]} [{sub}]")
    if anyerr:
        exit(1)
