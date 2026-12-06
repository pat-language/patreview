import sys

SPECIAL = set("\\.[]()*+?|^$-")
QUANT = set("*+?")


class PatternError(Exception):
    def __init__(self, col, msg):
        self.col = col
        self.msg = msg


# AST nodes: ("char", pred) ("bol",) ("eol",) ("cat", [nodes]) ("alt", [nodes])
# ("star", node) ("plus", node) ("opt", node)


class Parser:
    def __init__(self, pat):
        self.p = pat
        self.i = 0
        self.opens = []  # columns of the open groups

    def peek(self):
        return self.p[self.i] if self.i < len(self.p) else None

    def escape(self):
        """At a backslash: return the escaped character."""
        col = self.i + 1
        if self.i + 1 >= len(self.p):
            raise PatternError(col, "trailing backslash")
        c = self.p[self.i + 1]
        if c not in SPECIAL:
            raise PatternError(col, "bad escape")
        self.i += 2
        return c

    def parse(self):
        node = self.alt()
        if self.opens:
            raise PatternError(self.opens[-1], "unmatched (")
        return node

    def alt(self):
        branches = [self.cat()]
        while self.peek() == "|":
            self.i += 1
            branches.append(self.cat())
        return branches[0] if len(branches) == 1 else ("alt", branches)

    def cat(self):
        items = []
        repeatable = False
        while True:
            c = self.peek()
            if c is None or c == "|":
                break
            if c == ")":
                if not self.opens:
                    raise PatternError(self.i + 1, "unmatched )")
                break
            if c in QUANT:
                if not repeatable:
                    raise PatternError(self.i + 1, "nothing to repeat")
                items[-1] = ({"*": "star", "+": "plus", "?": "opt"}[c], items[-1])
                self.i += 1
                repeatable = False
                continue
            repeatable = True
            if c == "(":
                self.opens.append(self.i + 1)
                self.i += 1
                inner = self.alt()
                if self.peek() is None:
                    break  # unclosed group: reported by parse()
                self.opens.pop()
                self.i += 1
                items.append(inner)
            elif c == "[":
                items.append(self.cls())
            elif c in "^$":
                items.append(("bol",) if c == "^" else ("eol",))
                self.i += 1
                repeatable = False
            elif c == ".":
                items.append(("char", lambda ch: True))
                self.i += 1
            else:
                ch = self.escape() if c == "\\" else self.take()
                items.append(("char", lambda x, ch=ch: x == ch))
        return ("cat", items)

    def take(self):
        c = self.p[self.i]
        self.i += 1
        return c

    def cchar(self, start):
        """One class character; start is the column of the class's [."""
        c = self.peek()
        if c == "-":
            raise PatternError(self.i + 1, "bad class")
        if c == "\\":
            return self.escape()
        return self.take()

    def cls(self):
        start = self.i + 1
        self.i += 1
        negate = self.peek() == "^"
        if negate:
            self.i += 1
        ranges = []
        while True:
            c = self.peek()
            if c is None:
                raise PatternError(start, "unterminated class")
            if c == "]":
                if not ranges:
                    raise PatternError(start, "empty class")
                self.i += 1
                break
            lo_col = self.i + 1
            lo = self.cchar(start)
            hi = lo
            if self.peek() == "-":
                dash_col = self.i + 1
                self.i += 1
                if self.peek() is None:
                    raise PatternError(start, "unterminated class")
                if self.peek() == "]":
                    raise PatternError(dash_col, "bad class")
                hi = self.cchar(start)
                if hi < lo:
                    raise PatternError(lo_col, "bad range")
            ranges.append((lo, hi))
        return ("char", lambda x: any(a <= x <= b for a, b in ranges) != negate)


class NFA:
    """Thompson construction: states are ("char", pred, next), ("split", n1, n2),
    ("bol", next), ("eol", next), ("match",)."""

    def __init__(self, node):
        self.states = []
        self.start = self.build(node, self.add(("match",)))

    def add(self, st):
        self.states.append(list(st))
        return len(self.states) - 1

    def build(self, node, nxt):
        kind = node[0]
        if kind == "char":
            return self.add(("char", node[1], nxt))
        if kind in ("bol", "eol"):
            return self.add((kind, nxt))
        if kind == "cat":
            for sub in reversed(node[1]):
                nxt = self.build(sub, nxt)
            return nxt
        if kind == "alt":
            entries = [self.build(sub, nxt) for sub in node[1]]
            s = entries[-1]
            for e in reversed(entries[:-1]):
                s = self.add(("split", e, s))
            return s
        split = self.add(("split", None, nxt))
        body = self.build(node[1], split if kind != "opt" else nxt)
        self.states[split][1] = body
        return body if kind == "plus" else split

    def closure(self, threads, pos, n):
        """threads: dict state -> start; follow epsilon moves keeping the smallest start."""
        stack = list(threads.items())
        while stack:
            s, start = stack.pop()
            st = self.states[s]
            nexts = []
            if st[0] == "split":
                nexts = [st[1], st[2]]
            elif st[0] == "bol" and pos == 0:
                nexts = [st[1]]
            elif st[0] == "eol" and pos == n:
                nexts = [st[1]]
            for t in nexts:
                if t not in threads or threads[t] > start:
                    threads[t] = start
                    stack.append((t, start))
        return threads

    def search(self, text):
        """Leftmost-longest match: (start, end) or None."""
        n = len(text)
        best = None
        threads = {}
        for pos in range(n + 1):
            if best is None and self.start not in threads:
                threads[self.start] = pos
            threads = self.closure(threads, pos, n)
            for s, start in threads.items():
                if self.states[s][0] == "match":
                    if best is None or start < best[0] or (start == best[0] and pos > best[1]):
                        best = (start, pos)
            if best is not None:
                threads = {s: st for s, st in threads.items() if st <= best[0]}
            if pos == n or not threads and best is not None:
                break
            step = {}
            for s, start in threads.items():
                st = self.states[s]
                if st[0] == "char" and st[1](text[pos]):
                    t = st[2]
                    if t not in step or step[t] > start:
                        step[t] = start
            threads = step
        return best


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    out = []
    failed = False
    nfa = None
    for line in lines:
        if line.startswith("/"):
            out.append(line)
            try:
                nfa = NFA(Parser(line[1:-1]).parse())
            except PatternError as e:
                out.append(f"error: column {e.col}: {e.msg}")
                failed = True
                nfa = None
            continue
        if nfa is None:
            continue
        m = nfa.search(line)
        out.append("no match" if m is None else f"{m[0]} {m[1]} [{line[m[0]:m[1]]}]")
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(1 if failed else 0)


main()
