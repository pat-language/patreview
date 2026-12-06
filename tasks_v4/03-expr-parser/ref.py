import sys

OPERATORS = "+-*/%^()="


class ParseError(Exception):
    pass


class EvalError(Exception):
    pass


def tokenize(line):
    """List of (kind, text, column); kind is 'num', 'name', an operator character, or 'bad'."""
    tokens = []
    i = 0
    while i < len(line):
        c = line[i]
        if c == " ":
            i += 1
            continue
        start = i
        if c.isdigit():
            while i < len(line) and line[i].isdigit():
                i += 1
            tokens.append(("num", line[start:i], start + 1))
        elif c.isalpha() or c == "_":
            while i < len(line) and (line[i].isalnum() or line[i] == "_"):
                i += 1
            tokens.append(("name", line[start:i], start + 1))
        elif c in OPERATORS:
            i += 1
            tokens.append((c, c, start + 1))
        else:
            tokens.append(("bad", c, start + 1))
            break  # nothing after an unexpected character matters
    return tokens


class Parser:
    def __init__(self, line):
        self.tokens = tokenize(line)
        self.pos = 0
        self.end_column = len(line) + 1

    def peek(self):
        return self.tokens[self.pos][0] if self.pos < len(self.tokens) else "end"

    def fail(self):
        if self.pos >= len(self.tokens):
            raise ParseError(f"error at column {self.end_column}: unexpected end of input")
        kind, text, col = self.tokens[self.pos]
        what = "character" if kind == "bad" else "token"
        raise ParseError(f"error at column {col}: unexpected {what} '{text}'")

    def take(self, kind):
        if self.peek() != kind:
            self.fail()
        self.pos += 1
        return self.tokens[self.pos - 1]

    def line(self):
        target = None
        if self.peek() == "name" and self.pos + 1 < len(self.tokens) and self.tokens[self.pos + 1][0] == "=":
            target = self.tokens[self.pos][1]
            self.pos += 2
        tree = self.sum()
        if self.peek() != "end":
            self.fail()
        return target, tree

    def sum(self):
        left = self.product()
        while self.peek() in ("+", "-"):
            op = self.take(self.peek())[0]
            left = (op, left, self.product())
        return left

    def product(self):
        left = self.unary()
        while self.peek() in ("*", "/", "%"):
            op = self.take(self.peek())[0]
            left = (op, left, self.unary())
        return left

    def unary(self):
        if self.peek() == "-":
            self.pos += 1
            return ("neg", self.unary())
        return self.power()

    def power(self):
        base = self.atom()
        if self.peek() == "^":
            self.pos += 1
            return ("^", base, self.unary())
        return base

    def atom(self):
        kind = self.peek()
        if kind == "num":
            return ("num", int(self.take("num")[1]))
        if kind == "name":
            return ("var", self.take("name")[1])
        if kind == "(":
            self.pos += 1
            inner = self.sum()
            self.take(")")
            return inner
        self.fail()


def canon(node):
    kind = node[0]
    if kind == "num":
        return str(node[1])
    if kind == "var":
        return node[1]
    if kind == "neg":
        return f"(-{canon(node[1])})"
    return f"({canon(node[1])} {kind} {canon(node[2])})"


def tdiv(a, b):
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def arith(op, a, b):
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op in "/%":
        if b == 0:
            raise EvalError("division by zero")
        q = tdiv(a, b)
        return q if op == "/" else a - b * q
    if b < 0:
        raise EvalError("negative exponent")
    result = 1
    for _ in range(b):
        result *= a
    return result


def evaluate(node, env):
    kind = node[0]
    if kind == "num":
        return node[1]
    if kind == "var":
        if node[1] not in env:
            raise EvalError(f"undefined variable {node[1]}")
        return env[node[1]]
    if kind == "neg":
        return arith("-", 0, evaluate(node[1], env))
    left = evaluate(node[1], env)
    right = evaluate(node[2], env)
    return arith(kind, left, right)


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    env = {}
    out = []
    failed = False
    for line in lines:
        if line.strip(" ") == "":
            continue
        try:
            target, tree = Parser(line).line()
            value = evaluate(tree, env)
        except ParseError as e:
            out.append(str(e))
            failed = True
            continue
        except EvalError as e:
            out.append(f"error: {e}")
            failed = True
            continue
        if target is None:
            out.append(f"{canon(tree)} = {value}")
        else:
            env[target] = value
            out.append(f"{target} := {canon(tree)} = {value}")
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
