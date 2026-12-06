```pat
"""Two-pass assembler and stack machine: assemble stdin, report all errors or run it."""

def is_name(s: str) -> bool:
    """Whether s is a valid name.

    s: the text.
    returns: true for a letter or _ followed by letters, digits or _.
    """
    if len(s) == 0:
        return false
    for i, c in enumerate(s):
        letter = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'
        digit = c >= '0' and c <= '9'
        if not (letter or (i > 0 and digit)):
            return false
    return true

def is_int(s: str) -> bool:
    """Whether s is an integer token.

    s: the text.
    returns: true for an optional - and 1 to 18 digits.
    """
    var i = 0
    if len(s) > 0 and s[0] == '-':
        i = 1
    digits = len(s) - i
    if digits < 1 or digits > 18:
        return false
    for j in range(i, len(s)):
        if s[j] < '0' or s[j] > '9':
            return false
    return true

def is_reg(s: str) -> bool:
    """Whether s is a register token.

    s: the text.
    returns: true for r0..r7.
    """
    return len(s) == 2 and s[0] == 'r' and s[1] >= '0' and s[1] <= '7'

def kind_of(m: str) -> int:
    """Operand kind of a mnemonic.

    m: the mnemonic.
    returns: -1 unknown, 0 none, 1 integer, 2 register, 3 label.
    """
    if m in ["pop", "dup", "swap", "over", "add", "sub", "mul", "div", "mod", "eq", "lt", "peek", "poke", "ret", "print", "halt"]:
        return 0
    if m == "push":
        return 1
    if m == "load" or m == "store":
        return 2
    if m in ["jmp", "jz", "jnz", "call"]:
        return 3
    return -1

def need_of(m: str) -> int:
    """Stack values an instruction needs.

    m: the mnemonic.
    returns: the count.
    """
    if m in ["pop", "dup", "store", "peek", "jz", "jnz", "print"]:
        return 1
    if m in ["swap", "over", "add", "sub", "mul", "div", "mod", "eq", "lt", "poke"]:
        return 2
    return 0

def fail(line: int, msg: str):
    """Report a runtime error and exit with status 1.

    line: the source line.
    msg: the message.
    """
    print(f"runtime error at line {line}: {msg}")
    exit(1)

def run(ops: list[str], args: list[int], lns: list[int]):
    """Run the assembled program.

    ops: mnemonics.
    args: resolved operands.
    lns: source lines.
    """
    var stack: list[int] = []
    var calls: list[int] = []
    var regs = [0 for _ in range(8)]
    var mem = [0 for _ in range(256)]
    var pc = 0
    var steps = 0
    n = len(ops)
    while pc < n:
        m = ops[pc]
        ln = lns[pc]
        if steps >= 100000:
            fail(ln, "step limit exceeded")
        if len(stack) < need_of(m):
            fail(ln, "stack underflow")
        steps += 1
        var next = pc + 1
        top = len(stack) - 1
        if m == "push":
            stack.append(args[pc])
        elif m == "pop":
            stack.pop()
        elif m == "dup":
            stack.append(stack[top])
        elif m == "swap":
            stack.swap(top, top - 1)
        elif m == "over":
            stack.append(stack[top - 1])
        elif m in ["add", "sub", "mul", "div", "mod", "eq", "lt"]:
            b = stack[top]
            a = stack[top - 1]
            if (m == "div" or m == "mod") and b == 0:
                fail(ln, "division by zero")
            stack.pop()
            stack.pop()
            var r = 0
            if m == "add":
                r = a + b
            elif m == "sub":
                r = a - b
            elif m == "mul":
                r = a * b
            elif m == "div":
                r = a / b
            elif m == "mod":
                r = a - b * (a / b)
            elif m == "eq":
                r = 1 if a == b else 0
            else:
                r = 1 if a < b else 0
            stack.append(r)
        elif m == "load":
            stack.append(regs[args[pc]])
        elif m == "store":
            regs[args[pc]] = stack[top]
            stack.pop()
        elif m == "peek":
            a = stack[top]
            if a < 0 or a > 255:
                fail(ln, f"bad address {a}")
            stack.pop()
            stack.append(mem[a])
        elif m == "poke":
            a = stack[top]
            if a < 0 or a > 255:
                fail(ln, f"bad address {a}")
            v = stack[top - 1]
            stack.pop()
            stack.pop()
            mem[a] = v
        elif m == "jmp":
            next = args[pc]
        elif m == "jz" or m == "jnz":
            v = stack[top]
            stack.pop()
            if (m == "jz" and v == 0) or (m == "jnz" and v != 0):
                next = args[pc]
        elif m == "call":
            if len(calls) >= 256:
                fail(ln, "call stack overflow")
            calls.append(pc + 1)
            next = args[pc]
        elif m == "ret":
            if len(calls) == 0:
                fail(ln, "call stack empty")
            next = calls[len(calls) - 1]
            calls.pop()
        elif m == "print":
            v = stack[top]
            stack.pop()
            print(v)
        elif m == "halt":
            next = n
        pc = next
    print(f"halted after {steps} steps")

def main() throws IoError:
    """Assemble stdin and run it.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var labels: dict[str, int] = {}
    var errs: list[list[str]] = []
    var ins: list[list[str]] = []
    var ins_line: list[int] = []
    for li, line in enumerate(lines, 1):
        errs.append([])
        var code = line
        p = line.find(";")
        if p >= 0:
            code = line[0:p]
        toks = [w for w in code.split(" ") if w != ""]
        var k = 0
        while k < len(toks) and toks[k].ends_with(":"):
            tok = toks[k]
            name = tok[0:len(tok) - 1]
            if not is_name(name):
                errs[li - 1].append(f"bad label {tok}")
            elif name in labels:
                errs[li - 1].append(f"duplicate label {name}")
            else:
                labels.set(name, len(ins))
            k += 1
        if k < len(toks):
            ins.append(toks[k:])
            ins_line.append(li)
    var ops: list[str] = []
    var args: list[int] = []
    for j in range(len(ins)):
        t = ins[j]
        ln = ins_line[j]
        m = t[0]
        kind = kind_of(m)
        var arg = 0
        if kind < 0:
            errs[ln - 1].append(f"unknown instruction {m}")
        else:
            cnt = len(t) - 1
            want = 0 if kind == 0 else 1
            if cnt < want:
                errs[ln - 1].append("missing operand")
            elif cnt > want:
                errs[ln - 1].append("too many operands")
            elif kind == 1:
                if is_int(t[1]):
                    arg = t[1].parse_int().unwrap_or(0)
                else:
                    errs[ln - 1].append(f"bad number {t[1]}")
            elif kind == 2:
                if is_reg(t[1]):
                    arg = int(t[1][1]) - 48
                else:
                    errs[ln - 1].append(f"bad register {t[1]}")
            elif kind == 3:
                if not is_name(t[1]):
                    errs[ln - 1].append(f"bad label {t[1]}")
                else:
                    match labels.get(t[1]):
                        case Some(v):
                            arg = v
                        case None:
                            errs[ln - 1].append(f"undefined label {t[1]}")
        ops.append(m)
        args.append(arg)
    var any_err = false
    for i in range(len(errs)):
        for e in errs[i]:
            print(f"line {i + 1}: {e}")
            any_err = true
    if any_err:
        exit(2)
    run(ops, args, ins_line)
```