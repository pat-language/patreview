import operator
import sys

KEYWORDS = {"let", "print", "if", "else", "end", "while", "func", "return", "and", "or", "not"}
OPERATORS = ["==", "!=", "<=", ">=", "<", ">", "=", "+", "-", "*", "/", "%", "(", ")", ","]
# binary operators: precedence level (higher binds tighter); comparisons (level 3) do not chain
LEVEL = {"or": 1, "and": 2, "==": 3, "!=": 3, "<": 3, "<=": 3, ">": 3, ">=": 3,
         "+": 4, "-": 4, "*": 5, "/": 5, "%": 5}
OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "==": operator.eq, "!=": operator.ne,
       "<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}
MAX_DEPTH = 50


class StaticError(Exception):
    pass


class RunError(Exception):
    def __init__(self, message):
        self.message = message
        self.line = None


class Return(Exception):
    def __init__(self, value):
        self.value = value


def tokenize(text):
    tokens, i = [], 0
    while i < len(text):
        c = text[i]
        if c == " ":
            i += 1
        elif c.isdigit() or c.isalpha() or c == "_":
            j = i
            while j < len(text) and (text[j].isalnum() or text[j] == "_"):
                j += 1
            word = text[i:j]
            if word.isdigit():
                tokens.append(("int", int(word)))
            elif c.isdigit():  # a digit run directly followed by letters
                raise StaticError
            else:
                tokens.append((word, word) if word in KEYWORDS else ("name", word))
            i = j
        else:
            op = next((op for op in OPERATORS if text.startswith(op, i)), None)
            if op is None:
                raise StaticError
            tokens.append((op, op))
            i += len(op)
    return tokens


class Parser:
    def __init__(self, tokens):
        self.toks = tokens
        self.pos = 0

    def peek(self, k=0):
        p = self.pos + k
        return self.toks[p][0] if p < len(self.toks) else None

    def take(self, kind):
        if self.peek() != kind:
            raise StaticError
        self.pos += 1
        return self.toks[self.pos - 1][1]

    def expr(self, level=1):
        if level == 3 and self.peek() == "not":  # `not` sits between `and` and comparisons
            self.pos += 1
            return ("not", self.expr(3))
        operand = (lambda: self.expr(level + 1)) if level < 5 else self.unary
        left = operand()
        while LEVEL.get(self.peek()) == level:
            op = self.take(self.peek())
            left = (op, left, operand())
            if level == 3:
                break
        return left

    def unary(self):
        if self.peek() == "-":
            self.pos += 1
            return ("neg", self.unary())
        if self.peek() == "int":
            return ("int", self.take("int"))
        if self.peek() == "name":
            name = self.take("name")
            return ("call", name, self.items(self.expr)) if self.peek() == "(" else ("var", name)
        self.take("(")
        inner = self.expr()
        self.take(")")
        return inner

    def items(self, item):
        """A parenthesized, comma-separated, possibly empty list."""
        self.take("(")
        out = []
        while self.peek() != ")":
            if out:
                self.take(",")
            out.append(item())
        self.take(")")
        return out

    def statement(self):
        kind = self.peek()
        if kind == "name" and self.peek(1) == "(":
            st = ("call", self.unary())
        elif kind == "name" or kind == "let":
            self.pos += kind == "let"
            name = self.take("name")
            self.take("=")
            st = ("let" if kind == "let" else "set", name, self.expr())
        elif kind == "print":
            self.pos += 1
            st = ("print", [self.expr()])
            while self.peek() == ",":
                self.pos += 1
                st[1].append(self.expr())
        elif kind in ("if", "while", "return"):
            self.pos += 1
            st = (kind, self.expr())
        elif kind in ("else", "end"):
            self.pos += 1
            st = (kind,)
        elif kind == "func":
            self.pos += 1
            st = ("func", self.take("name"), self.items(lambda: self.take("name")))
        else:
            raise StaticError
        if self.pos != len(self.toks):
            raise StaticError
        return st


def build(lines):
    """Parses and checks the whole program; returns (top-level statements, functions)."""
    funcs, top = {}, []
    stack = []  # open blocks: [kind, line, node]; node["body"] is the list being filled
    for num, raw in enumerate(lines, 1):
        try:
            tokens = tokenize(raw.split("#", 1)[0])
            if not tokens:
                continue
            st = Parser(tokens).statement()
        except StaticError:
            raise StaticError(f"line {num}: syntax error")
        kind = st[0]
        body = stack[-1][2]["body"] if stack else top
        if kind == "func":
            name, params = st[1], st[2]
            if stack:
                raise StaticError(f"line {num}: nested func")
            if name in funcs:
                raise StaticError(f"line {num}: duplicate func {name}")
            for i, p in enumerate(params):
                if p in params[:i]:
                    raise StaticError(f"line {num}: duplicate parameter {p}")
            funcs[name] = {"params": params, "body": []}
            stack.append(["func", num, funcs[name]])
        elif kind == "return" and not any(b[0] == "func" for b in stack):
            raise StaticError(f"line {num}: return outside func")
        elif kind in ("if", "while"):
            node = {"then": [], "else": None}
            node["body"] = node["then"]
            body.append((num, kind, st[1], node))
            stack.append([kind, num, node])
        elif kind == "else":
            if not stack or stack[-1][0] != "if":
                raise StaticError(f"line {num}: unexpected else")
            node = stack[-1][2]
            node["body"] = node["else"] = []
            stack[-1][0] = "if-else"
        elif kind == "end":
            if not stack:
                raise StaticError(f"line {num}: unexpected end")
            stack.pop()
        else:
            body.append((num,) + st)
    if stack:
        raise StaticError(f"line {stack[-1][1]}: missing end")
    return top, funcs


def tdiv(a, b):
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def arith(op, a, b):
    if op in ("/", "%"):
        if b == 0:
            raise RunError("division by zero")
        return tdiv(a, b) if op == "/" else a - b * tdiv(a, b)
    return int(OPS[op](a, b))


class Interpreter:
    def __init__(self, funcs):
        self.funcs = funcs
        self.depth = 0

    def run(self, body, env):
        for num, kind, *rest in body:
            try:
                self.execute(kind, rest, env)
            except RunError as e:
                if e.line is None:  # the innermost statement is where the error happened
                    e.line = num
                raise

    def execute(self, kind, rest, env):
        if kind == "let":
            env[rest[0]] = self.eval(rest[1], env)
        elif kind == "set":
            value = self.eval(rest[1], env)
            if rest[0] not in env:
                raise RunError(f"undefined variable {rest[0]}")
            env[rest[0]] = value
        elif kind == "call":
            self.eval(rest[0], env)
        elif kind == "print":
            values = [self.eval(e, env) for e in rest[0]]
            print(" ".join(map(str, values)))
        elif kind == "return":
            raise Return(self.eval(rest[0], env))
        elif kind == "if":
            if self.eval(rest[0], env) != 0:
                self.run(rest[1]["then"], env)
            elif rest[1]["else"] is not None:
                self.run(rest[1]["else"], env)
        elif kind == "while":
            while self.eval(rest[0], env) != 0:
                self.run(rest[1]["then"], env)

    def eval(self, node, env):
        kind = node[0]
        if kind == "int":
            return node[1]
        if kind == "var":
            if node[1] not in env:
                raise RunError(f"undefined variable {node[1]}")
            return env[node[1]]
        if kind == "neg":
            return arith("-", 0, self.eval(node[1], env))
        if kind == "not":
            return int(self.eval(node[1], env) == 0)
        if kind in ("and", "or"):  # short-circuit: the right side is evaluated only when needed
            left = self.eval(node[1], env) != 0
            if left == (kind == "or"):
                return int(left)
            return int(self.eval(node[2], env) != 0)
        if kind == "call":
            return self.call(node[1], node[2], env)
        left = self.eval(node[1], env)
        return arith(kind, left, self.eval(node[2], env))

    def call(self, name, args, env):
        func = self.funcs.get(name)
        if func is None:
            raise RunError(f"undefined function {name}")
        if len(args) != len(func["params"]):
            raise RunError(f"wrong number of arguments for {name}")
        values = [self.eval(a, env) for a in args]
        if self.depth == MAX_DEPTH:
            raise RunError("stack overflow")
        self.depth += 1
        try:
            self.run(func["body"], dict(zip(func["params"], values)))
            return 0
        except Return as r:
            return r.value
        finally:
            self.depth -= 1


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    try:
        top, funcs = build(lines)
    except StaticError as e:
        print(e)
        sys.exit(2)
    try:
        Interpreter(funcs).run(top, {})
    except RunError as e:
        print(f"line {e.line}: {e.message}")
        sys.exit(1)


if __name__ == "__main__":
    main()
