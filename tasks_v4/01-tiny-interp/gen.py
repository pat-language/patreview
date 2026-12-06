import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit
import importlib.util, io, contextlib

rng = random.Random(101)
HERE = os.path.dirname(os.path.abspath(__file__))

# The reference, instrumented: every value computed must fit in 64 bits (the statement's promise).
spec = importlib.util.spec_from_file_location("interpref", os.path.join(HERE, "ref.py"))
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)
_arith = ref.arith


class Overflow(Exception):
    pass


def checked(op, a, b):
    v = _arith(op, a, b)
    if not -2 ** 63 <= v < 2 ** 63:
        raise Overflow
    return v


ref.arith = checked


class TooSlow(Exception):
    pass


_execute = ref.Interpreter.execute
budget = [0]


def counted(self, kind, rest, env):
    budget[0] += 1
    if budget[0] > 40000:
        raise TooSlow
    return _execute(self, kind, rest, env)


ref.Interpreter.execute = counted


def outcome(text):
    """'static', 'runtime', 'ok' or 'overflow' for a program, by running the instrumented reference."""
    lines = text.split("\n")[:-1]
    for line in lines:
        for word in line.replace("(", " ").replace(")", " ").split():
            assert not (word.isdigit() and len(word) > 18)
    try:
        top, funcs = ref.build(lines)
    except ref.StaticError:
        return "static"
    budget[0] = 0
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            ref.Interpreter(funcs).run(top, {})
    except Overflow:
        return "overflow"
    except TooSlow:
        return "slow"
    except ref.RunError:
        return "runtime"
    return "ok"


def lines(ls):
    return "".join(l + "\n" for l in ls)


class Program:
    """A random program: functions f0..fk (fi calls only fj, j < i) and top-level code."""

    def __init__(self, nfuncs, ntop, depth):
        self.out = []
        self.funcs = []  # (name, arity)
        self.depth = depth
        self.counter = 0
        for i in range(nfuncs):
            self.function(i)
        self.scope = []
        for _ in range(ntop):
            self.statement(0, None)

    def fresh(self, prefix):
        self.counter += 1
        return f"{prefix}{self.counter}"

    def put(self, level, text):
        comment = "   # " + rng.choice(["note", "x", "update"]) if rng.random() < 0.05 else ""
        self.out.append("    " * level + text + comment)

    def atom(self, callable_funcs):
        r = rng.random()
        if r < 0.45 and self.scope:
            return rng.choice(self.scope)
        if r < 0.55 and callable_funcs:
            name, arity = rng.choice(callable_funcs)
            return f"{name}({', '.join(self.expr(1, []) for _ in range(arity))})"
        return str(rng.choice([rng.randint(0, 9), rng.randint(0, 9), rng.randint(10, 1000)]))

    def expr(self, d, callable_funcs):
        if d == 0 or rng.random() < 0.3:
            a = self.atom(callable_funcs)
            return "-" + a if rng.random() < 0.1 else a
        a, b = self.expr(d - 1, callable_funcs), self.expr(d - 1, callable_funcs)
        r = rng.random()
        if r < 0.5:
            return f"{a} {rng.choice(['+', '-', '*', '+', '-'])} {b}"
        if r < 0.6:
            return f"({a}) {rng.choice(['/', '%'])} {rng.randint(1, 9)}"
        if r < 0.75:
            return f"({a} {rng.choice(['==', '!=', '<', '<=', '>', '>='])} {b})"
        if r < 0.85:
            return f"({a}) {rng.choice(['and', 'or'])} ({b})"
        if r < 0.9:
            return f"(not {a})"
        return f"({a} {rng.choice(['+', '-'])} {b}) * {rng.randint(-3, 3)}"

    def bounded(self, callable_funcs):
        return f"({self.expr(2, callable_funcs)}) % {rng.choice([97, 1000, 65521])}"

    def statement(self, level, callable_funcs):
        callable_funcs = self.funcs if callable_funcs is None else callable_funcs
        r = rng.random()
        if r < 0.25 or not self.scope:
            targets = [v for v in self.scope if v[0] != "i"]
            name = self.fresh("v") if rng.random() < 0.6 or not targets else rng.choice(targets)
            self.put(level, f"let {name} = {self.bounded(callable_funcs)}")
            if name not in self.scope:
                self.scope.append(name)
        elif r < 0.45 and any(v[0] != "i" for v in self.scope):
            target = rng.choice([v for v in self.scope if v[0] != "i"])
            self.put(level, f"{target} = {self.bounded(callable_funcs)}")
        elif r < 0.65:
            items = [self.expr(2, callable_funcs) for _ in range(rng.randint(1, 3))]
            self.put(level, "print " + ", ".join(items))
        elif r < 0.75 and callable_funcs:
            name, arity = rng.choice(callable_funcs)
            self.put(level, f"{name}({', '.join(self.expr(1, callable_funcs) for _ in range(arity))})")
        elif r < 0.88 and level < self.depth:
            self.put(level, "if " + self.expr(2, callable_funcs))
            saved = list(self.scope)
            for _ in range(rng.randint(1, 3)):
                self.statement(level + 1, callable_funcs)
            if rng.random() < 0.5:
                self.scope = list(saved)
                self.put(level, "else")
                for _ in range(rng.randint(1, 3)):
                    self.statement(level + 1, callable_funcs)
            self.scope = saved  # a variable created in one branch may not exist
            self.put(level, "end")
        elif level < self.depth:
            c = self.fresh("i")
            self.put(level, f"let {c} = 0")
            self.put(level, f"while {c} < {rng.randint(0, 6)}")
            saved = list(self.scope)
            self.scope.append(c)
            for _ in range(rng.randint(1, 4)):
                self.statement(level + 1, callable_funcs)
            self.put(level + 1, f"{c} = {c} + 1")
            self.scope = saved
            self.put(level, "end")
        else:
            self.put(level, "print " + self.expr(1, callable_funcs))

    def function(self, i):
        name = f"f{i}"
        params = [self.fresh("p") for _ in range(rng.randint(0, 3))]
        self.put(0, f"func {name}({', '.join(params)})")
        self.scope = list(params)
        callable_funcs = self.funcs[max(0, i - 3):]
        for _ in range(rng.randint(1, 5)):
            self.statement(1, callable_funcs)
        if rng.random() < 0.8:
            self.put(1, "return " + self.expr(2, callable_funcs))
        self.put(0, "end")
        self.funcs.append((name, len(params)))


STATIC = ["print 1 +", "let = 3", "let x 3", "x == 1", "print", "if", "while", "end end", "else 1",
          "func (a)", "func f(1)", "print 1,", "let if = 2", "print 3 ! 4", "print 12ab", "print a < b < c",
          "print (1", "return", "func g(a,)", "print f(,)", "print 1 + not 0", "x = = 2", "print 1\t+ 1"]


def inject_static(prog):
    out = list(prog.out)
    r = rng.random()
    i = rng.randint(0, len(out))
    if r < 0.4:
        out.insert(i, "  " + rng.choice(STATIC))
    elif r < 0.55:
        out.insert(i, rng.choice(["end", "else", "return 0"]))
    elif r < 0.7:
        name, arity = rng.choice(prog.funcs)
        out += [f"func {name}()", "end"]
    elif r < 0.85:
        out += ["func dup_params(a, b, a)", "end"]
    else:
        out = out[:i] + ["if 1"] + out[i:]
    return lines(out)


def inject_runtime(prog, kind):
    out = list(prog.out)
    if kind == "global":
        # a function body reads a top-level variable
        out.insert(1, "    let leak = " + (rng.choice(prog.scope) if prog.scope else "missing"))
    elif kind == "divzero":
        out.append(f"print 1, {rng.choice(prog.scope)} / ({rng.choice(prog.scope)} - {rng.choice(prog.scope)})")
        out.append("print 7 % 0")
    elif kind == "nofunc":
        out.insert(rng.randint(len(out) // 2, len(out)), "print nothing_here(1)")
    elif kind == "arity":
        name, arity = rng.choice(prog.funcs)
        out.append(f"print {name}({', '.join(['1'] * (arity + 1))})")
    else:
        out.append("never_declared = 1")
    return lines(out)


def draw(make, want, *args):
    for _ in range(2000):
        prog = Program(*args)
        text = make(prog)
        if outcome(text) == want:
            return text
    raise SystemExit(f"cannot draw a {want} program")


hand_semantics = lines([
    "# every operator and evaluation order",
    "func show(x)",
    "    print x",
    "    return x",
    "end",
    "func fact(n)",
    "    if n <= 1",
    "        return 1",
    "    end",
    "    return n * fact(n - 1)",
    "end",
    "func ack(m, n)",
    "    if m == 0",
    "        return n + 1",
    "    else",
    "        if n == 0",
    "            return ack(m - 1, 1)",
    "        end",
    "    end",
    "    return ack(m - 1, ack(m, n - 1))",
    "end",
    "func nothing()",
    "end",
    "print 7 / 2, -7 / 2, 7 / -2, -7 / -2, 7 % 3, -7 % 3, 7 % -3, -7 % -3, 0 / 5",
    "print 1 + 2 * 3 - 4 / 2 % 3, (1 + 2) * 3, - - 5, -(-5) - -5, 2 - 3 - 4",
    "print 1 < 2, 2 < 1, 2 <= 2, 3 >= 4, 5 == 5, 5 != 5, 1 + 1 == 2, 0 > -1",
    "print not 0, not 7, not not 7, not 1 == 2, not 0 and 0, 0 or not 0",
    "print 2 and 3, 2 and 0, 0 or 0, -3 or 0, 1 or 0 and 0",
    "print show(1) or show(2), show(0) and show(3), show(0) or show(4)",
    "print show(10), show(20) + show(30)",
    "show(99)",
    "print fact(20), ack(2, 3), nothing(), fact(0)",
    "let a = 5",
    "let a = a + 1",
    "a = a * 2",
    "print a",
    "func scope(a)",
    "    let b = a + 1",
    "    a = b * 10",
    "    return a",
    "end",
    "print scope(a), a",
    "let i = 0",
    "let s = 0",
    "while i < 100",
    "    if i % 3 == 0 or i % 5 == 0",
    "        s = s + i",
    "    end",
    "    i = i + 1",
    "end",
    "print s, i",
    "print 999999999999999999 * 9, -999999999999999999 - 999999999999999999 * 8",
    "print 0003 + 0, (((((1)))))",
    "  print   1+2*3   ,4   # spaces and a comment",
    "",
    "# only a comment",
    "let f = 3",
    "print f, f0(f)",
    "func f0(f)",
    "    return f * f",
    "end",
])

recursion = lines([
    "func depth(n)",
    "    if n == 0",
    "        return 0",
    "    end",
    "    return 1 + depth(n - 1)",
    "end",
    "func wrap(n)",
    "    return depth(n)",
    "end",
    "print depth(49)",
    "print wrap(49)",
    "print depth(50)",
    "print 1",
    "print wrap(50)",
    "print 2",
])

missing_end = lines([
    "func outer(a)",
    "    while a > 0",
    "        if a == 3",
    "            print a",
    "        else",
    "            a = a - 1",
    "        end",
    "    # the while is never closed",
    "    return a",
])

else_twice = lines([
    "let x = 1",
    "if x",
    "    if x == 2",
    "        print 1",
    "    else",
    "        print 2",
    "    else",
    "        print 3",
    "    end",
    "end",
    "return x",
])

arity_first = lines([
    "func pair(a, b)",
    "    return a * 10 + b",
    "end",
    "func one(a)",
    "    print a",
    "    return a",
    "end",
    "print pair(1, 2), one(3)",
    "print pair(one(4), one(5))",
    "print 7, one(1 / 0, 2)",
])

tests = [
    "",
    hand_semantics,
    recursion,
    missing_end,
    else_twice,
    arity_first,
    draw(lambda p: inject_runtime(p, "global"), "runtime", 3, 12, 2),
    draw(lambda p: lines(p.out), "ok", 25, 300, 3),
    draw(inject_static, "static", 15, 150, 3),
    draw(lambda p: inject_runtime(p, rng.choice(["divzero", "nofunc", "assign"])), "runtime", 12, 120, 3),
]
for t in tests:
    assert outcome(t) not in ("overflow", "slow")
emit(__file__, tests)
