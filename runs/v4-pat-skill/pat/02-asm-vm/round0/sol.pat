"""Two-pass assembler and stack machine."""

def is_name(t: str) -> bool:
    """Tell whether a token is a valid name.

    t: the token.
    returns: true for a valid name.
    """
    if len(t) == 0:
        return false
    var i = 0
    for c in t:
        alpha = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'
        digit = c >= '0' and c <= '9'
        if i == 0 and not alpha:
            return false
        if not alpha and not digit:
            return false
        i += 1
    return true

def parse_num(t: str) -> Option[int]:
    """Parse an integer token of the language.

    t: the token.
    returns: the value, or None.
    """
    var s = t
    var neg = false
    if len(s) > 0 and s[0] == '-':
        neg = true
        s = s[1:]
    if len(s) < 1 or len(s) > 18:
        return None
    var v = 0
    for c in s:
        if c < '0' or c > '9':
            return None
        v = v * 10 + (int(c) - 48)
    if neg:
        return Some(-v)
    return Some(v)

def reg_of(t: str) -> int:
    """Register number of a token.

    t: the token.
    returns: 0..7, or -1.
    """
    if len(t) == 2 and t[0] == 'r' and t[1] >= '0' and t[1] <= '7':
        return int(t[1]) - 48
    return -1

def kind(m: str) -> str:
    """Operand kind of a mnemonic.

    m: the mnemonic.
    returns: none, int, reg, lab, or empty if unknown.
    """
    if m == "push":
        return "int"
    if m == "load" or m == "store":
        return "reg"
    if m == "jmp" or m == "jz" or m == "jnz" or m == "call":
        return "lab"
    for k in ["pop", "dup", "swap", "over", "add", "sub", "mul", "div", "mod", "eq", "lt", "peek", "poke", "ret", "print", "halt"]:
        if k == m:
            return "none"
    return ""

def needs(m: str) -> int:
    """Stack values needed by a mnemonic.

    m: the mnemonic.
    returns: the count.
    """
    if m == "pop" or m == "dup" or m == "store" or m == "peek" or m == "jz" or m == "jnz" or m == "print":
        return 1
    if m == "swap" or m == "over" or m == "add" or m == "sub" or m == "mul" or m == "div" or m == "mod" or m == "eq" or m == "lt" or m == "poke":
        return 2
    return 0

def tokens_of(line: str) -> list[str]:
    """Strip the comment and split a line.

    line: the raw line.
    returns: its tokens.
    """
    var t = line
    p = t.find(";")
    if p >= 0:
        t = t[0:p]
    return [w for w in t.split(" ") if w != ""]

def fail(line: int, msg: str):
    """Report a runtime error and exit.

    line: source line.
    msg: the message.
    """
    print(f"runtime error at line {line}: {msg}")
    exit(1)

def main() throws IoError:
    """Assemble and run the program on stdin.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var defined: dict[str, int] = {}
    var seen: set[str] = set()
    var errs: list[str] = []
    var ops: list[str] = []
    var args: list[int] = []
    var srcl: list[int] = []
    var labrefs: list[str] = []
    # pass 1: labels and instruction table
    for idx, raw in enumerate(lines, 1):
        toks = tokens_of(raw)
        var k = 0
        while k < len(toks) and toks[k].ends_with(":"):
            t = toks[k]
            name = t[0:len(t) - 1]
            if not is_name(name):
                errs.append(f"line {idx}: bad label {t}")
            elif name in seen:
                errs.append(f"line {idx}: duplicate label {name}")
            else:
                seen.add(name)
                defined[name] = len(ops)
            k += 1
        if k >= len(toks):
            continue
        m = toks[k]
        kd = kind(m)
        if kd == "":
            errs.append(f"line {idx}: unknown instruction {m}")
            continue
        nops = len(toks) - k - 1
        want = 0 if kd == "none" else 1
        if nops < want:
            errs.append(f"line {idx}: missing operand")
            continue
        if nops > want:
            errs.append(f"line {idx}: too many operands")
            continue
        var arg = 0
        var rf = ""
        if kd != "none":
            o = toks[k + 1]
            if kd == "int":
                match parse_num(o):
                    case Some(v):
                        arg = v
                    case None:
                        errs.append(f"line {idx}: bad number {o}")
                        continue
            elif kd == "reg":
                arg = reg_of(o)
                if arg < 0:
                    errs.append(f"line {idx}: bad register {o}")
                    continue
            else:
                if not is_name(o):
                    errs.append(f"line {idx}: bad label {o}")
                    continue
                rf = o
        ops.append(m)
        args.append(arg)
        srcl.append(idx)
        labrefs.append(rf)
    # undefined labels need the full table: re-walk keeping line order
    var final: list[str] = []
    var bad_lines: dict[int, list[str]] = {}
    for i in range(len(ops)):
        if labrefs[i] != "" and not (labrefs[i] in defined):
            if srcl[i] not in bad_lines:
                bad_lines[srcl[i]] = []
            bad_lines[srcl[i]].append(f"undefined label {labrefs[i]}")
        elif labrefs[i] != "":
            args[i] = defined[labrefs[i]]
    # merge errors by line number (stable)
    var items: list[(int, int, str)] = []
    var seq = 0
    for e in errs:
        rest = e[5:]
        n = int(rest[0:rest.find(":")])
        items.append((n, seq, e))
        seq += 1
    for ln, msgs in bad_lines.items():
        for mm in msgs:
            items.append((ln, seq, f"line {ln}: {mm}"))
            seq += 1
    if len(items) > 0:
        sorted_items = sorted(items)
        for it in sorted_items:
            print(it[2])
        exit(2)
    # run
    var stack: list[int] = []
    var calls: list[int] = []
    var regs = [0 for _ in range(8)]
    var mem = [0 for _ in range(256)]
    var pc = 0
    var steps = 0
    n_ops = len(ops)
    while pc < n_ops:
        m = ops[pc]
        ln = srcl[pc]
        if steps >= 100000:
            fail(ln, "step limit exceeded")
        if len(stack) < needs(m):
            fail(ln, "stack underflow")
        var nxt = pc + 1
        if m == "div" or m == "mod":
            if stack[len(stack) - 1] == 0:
                fail(ln, "division by zero")
        if m == "peek" or m == "poke":
            a = stack[len(stack) - 1]
            if a < 0 or a > 255:
                fail(ln, f"bad address {a}")
        if m == "call" and len(calls) >= 256:
            fail(ln, "call stack overflow")
        if m == "ret" and len(calls) == 0:
            fail(ln, "call stack empty")
        steps += 1
        if m == "push":
            stack.append(args[pc])
        elif m == "pop":
            stack.pop()
        elif m == "dup":
            stack.append(stack[len(stack) - 1])
        elif m == "swap":
            var b = stack.pop().unwrap()
            var a = stack.pop().unwrap()
            stack.append(b)
            stack.append(a)
        elif m == "over":
            stack.append(stack[len(stack) - 2])
        elif m == "load":
            stack.append(regs[args[pc]])
        elif m == "store":
            regs[args[pc]] = stack.pop().unwrap()
        elif m == "peek":
            a = stack.pop().unwrap()
            stack.append(mem[a])
        elif m == "poke":
            a = stack.pop().unwrap()
            v = stack.pop().unwrap()
            mem[a] = v
        elif m == "jmp":
            nxt = args[pc]
        elif m == "jz":
            if stack.pop().unwrap() == 0:
                nxt = args[pc]
        elif m == "jnz":
            if stack.pop().unwrap() != 0:
                nxt = args[pc]
        elif m == "call":
            calls.append(pc + 1)
            nxt = args[pc]
        elif m == "ret":
            nxt = calls.pop().unwrap()
        elif m == "print":
            print(stack.pop().unwrap())
        elif m == "halt":
            break
        else:
            b = stack.pop().unwrap()
            a = stack.pop().unwrap()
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
                r = a % b
            elif m == "eq":
                r = 1 if a == b else 0
            else:
                r = 1 if a < b else 0
            stack.append(r)
        pc = nxt
    print(f"halted after {steps} steps")
