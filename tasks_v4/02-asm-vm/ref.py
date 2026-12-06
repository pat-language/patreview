import re
import sys

NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
NUMBER = re.compile(r"-?[0-9]{1,18}")
REGISTER = re.compile(r"r[0-7]")

# mnemonic -> operand kind (None, "number", "register", "label")
OPERAND = {
    "push": "number", "load": "register", "store": "register",
    "jmp": "label", "jz": "label", "jnz": "label", "call": "label",
}
for m in ("pop", "dup", "swap", "over", "add", "sub", "mul", "div", "mod",
          "eq", "lt", "peek", "poke", "ret", "print", "halt"):
    OPERAND[m] = None

# minimum stack depth each instruction needs
NEEDS = {"pop": 1, "dup": 1, "print": 1, "jz": 1, "jnz": 1, "store": 1, "peek": 1,
         "swap": 2, "over": 2, "add": 2, "sub": 2, "mul": 2, "div": 2, "mod": 2,
         "eq": 2, "lt": 2, "poke": 2}

STEP_LIMIT = 100000
MEMORY = 256
CALL_DEPTH = 256


class RuntimeFault(Exception):
    pass


def tdiv(a, b):
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def arith(op, a, b):
    if op == "add":
        return a + b
    if op == "sub":
        return a - b
    if op == "mul":
        return a * b
    if op == "div":
        return tdiv(a, b)
    return a - b * tdiv(a, b)


def assemble(lines):
    """Returns (program, errors); program is a list of (line, mnemonic, operand)."""
    errors = []
    labels = {}           # name -> index of the next instruction at or after its line
    parsed = []           # (line, tokens) of the lines holding an instruction
    for num, raw in enumerate(lines, 1):
        tokens = [t for t in raw.split(";", 1)[0].split(" ") if t]
        while tokens and tokens[0].endswith(":"):
            tok = tokens.pop(0)
            name = tok[:-1]
            if not NAME.fullmatch(name):
                errors.append((num, f"bad label {tok}"))
            elif name in labels:
                errors.append((num, f"duplicate label {name}"))
            else:
                labels[name] = len(parsed)
        if tokens:
            parsed.append((num, tokens))

    program = []
    for num, tokens in parsed:
        mnem, args = tokens[0], tokens[1:]
        if mnem not in OPERAND:
            errors.append((num, f"unknown instruction {mnem}"))
            continue
        kind = OPERAND[mnem]
        want = 0 if kind is None else 1
        if len(args) < want:
            errors.append((num, "missing operand"))
            continue
        if len(args) > want:
            errors.append((num, "too many operands"))
            continue
        operand = None
        if kind == "number":
            if not NUMBER.fullmatch(args[0]):
                errors.append((num, f"bad number {args[0]}"))
                continue
            operand = int(args[0])
        elif kind == "register":
            if not REGISTER.fullmatch(args[0]):
                errors.append((num, f"bad register {args[0]}"))
                continue
            operand = int(args[0][1])
        elif kind == "label":
            if not NAME.fullmatch(args[0]):
                errors.append((num, f"bad label {args[0]}"))
                continue
            if args[0] not in labels:
                errors.append((num, f"undefined label {args[0]}"))
                continue
            operand = labels[args[0]]
        program.append((num, mnem, operand))
    return program, errors


def run(program, out):
    stack, calls = [], []
    regs = [0] * 8
    mem = [0] * MEMORY
    pc = steps = 0
    while pc < len(program):
        line, op, arg = program[pc]
        try:
            if steps == STEP_LIMIT:
                raise RuntimeFault("step limit exceeded")
            if len(stack) < NEEDS.get(op, 0):
                raise RuntimeFault("stack underflow")
            pc += 1
            if op == "push":
                stack.append(arg)
            elif op == "pop":
                stack.pop()
            elif op == "dup":
                stack.append(stack[-1])
            elif op == "swap":
                stack[-1], stack[-2] = stack[-2], stack[-1]
            elif op == "over":
                stack.append(stack[-2])
            elif op in ("add", "sub", "mul", "div", "mod"):
                if op in ("div", "mod") and stack[-1] == 0:
                    raise RuntimeFault("division by zero")
                b = stack.pop()
                a = stack.pop()
                stack.append(arith(op, a, b))
            elif op in ("eq", "lt"):
                b = stack.pop()
                a = stack.pop()
                stack.append(int(a == b if op == "eq" else a < b))
            elif op == "load":
                stack.append(regs[arg])
            elif op == "store":
                regs[arg] = stack.pop()
            elif op == "peek":
                addr = stack.pop()
                if not 0 <= addr < MEMORY:
                    raise RuntimeFault(f"bad address {addr}")
                stack.append(mem[addr])
            elif op == "poke":
                addr = stack.pop()
                if not 0 <= addr < MEMORY:
                    raise RuntimeFault(f"bad address {addr}")
                mem[addr] = stack.pop()
            elif op == "jmp":
                pc = arg
            elif op == "jz":
                if stack.pop() == 0:
                    pc = arg
            elif op == "jnz":
                if stack.pop() != 0:
                    pc = arg
            elif op == "call":
                if len(calls) == CALL_DEPTH:
                    raise RuntimeFault("call stack overflow")
                calls.append(pc)
                pc = arg
            elif op == "ret":
                if not calls:
                    raise RuntimeFault("call stack empty")
                pc = calls.pop()
            elif op == "print":
                out.append(str(stack.pop()))
            elif op == "halt":
                steps += 1
                break
            steps += 1
        except RuntimeFault as e:
            out.append(f"runtime error at line {line}: {e}")
            return 1
    out.append(f"halted after {steps} steps")
    return 0


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    program, errors = assemble(lines)
    out = []
    if errors:
        errors.sort(key=lambda e: e[0])
        out = [f"line {n}: {msg}" for n, msg in errors]
        code = 2
    else:
        code = run(program, out)
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(code)


if __name__ == "__main__":
    main()
