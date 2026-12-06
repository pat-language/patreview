```pat
"""Two-pass assembler and stack machine."""

from std.fs import read_file


def tokens(line: str) -> list[str]:
    """Split a line into tokens, comment removed.

    line: the source line.
    returns: its tokens.
    """
    var body = line
    idx = line.find(";")
    if idx >= 0:
        body = line.byte_slice(0, idx)
    var out: list[str] = []
    for t in body.split(" "):
        if len(t) > 0:
            out.append(t)
    return out


def is_name(s: str) -> bool:
    """Tell whether a string is a valid name.

    s: the text.
    returns: true for a valid name.
    """
    n = len(s)
    if n == 0:
        return false
    for i in range(n):
        b = int(s.byte(i))
        letter = (b >= 65 and b <= 90) or (b >= 97 and b <= 122) or b == 95
        digit = b >= 48 and b <= 57
        if i == 0:
            if not letter:
                return false
        elif not (letter or digit):
            return false
    return true


def is_int(s: str) -> bool:
    """Tell whether a string is an integer token.

    s: the text.
    returns: true for an integer.
    """
    n = len(s)
    var start = 0
    if n > 0 and int(s.byte(0)) == 45:
        start = 1
    digits = n - start
    if digits < 1 or digits > 18:
        return false
    for i in range(start, n):
        b = int(s.byte(i))
        if b < 48 or b > 57:
            return false
    return true


def reg_index(s: str) -> int:
    """The register number of a token.

    s: the token.
    returns: 0 to 7, or -1 when it is not a register.
    """
    if len(s) == 2 and int(s.byte(0)) == 114:
        d = int(s.byte(1))
        if d >= 48 and d <= 55:
            return d - 48
    return -1


def kind(m: str) -> int:
    """The operand kind of a mnemonic.

    m: the mnemonic.
    returns: -1 unknown, 0 none, 1 integer, 2 register, 3 label.
    """
    match m:
        case "push":
            return 1
        case "load":
            return 2
        case "store":
            return 2
        case "jmp":
            return 3
        case "jz":
            return 3
        case "jnz":
            return 3
        case "call":
            return 3
        case "pop":
            return 0
        case "dup":
            return 0
        case "swap":
            return 0
        case "over":
            return 0
        case "add":
            return 0
        case "sub":
            return 0
        case "mul":
            return 0
        case "div":
            return 0
        case "mod":
            return 0
        case "eq":
            return 0
        case "lt":
            return 0
        case "peek":
            return 0
        case "poke":
            return 0
        case "ret":
            return 0
        case "print":
            return 0
        case "halt":
            return 0
        case _:
            return -1


def needs(m: str) -> int:
    """The data stack values an instruction needs.

    m: the mnemonic.
    returns: the count.
    """
    match m:
        case "pop":
            return 1
        case "dup":
            return 1
        case "store":
            return 1
        case "peek":
            return 1
        case "jz":
            return 1
        case "jnz":
            return 1
        case "print":
            return 1
        case "swap":
            return 2
        case "over":
            return 2
        case "add":
            return 2
        case "sub":
            return 2
        case "mul":
            return 2
        case "div":
            return 2
        case "mod":
            return 2
        case "eq":
            return 2
        case "lt":
            return 2
        case "poke":
            return 2
        case _:
            return 0


def run(ops: list[str], args: list[int], lns: list[int]) -> int:
    """Run the assembled program.

    ops: the mnemonics.
    args: the operands.
    lns: the source line of each instruction.
    returns: the exit code.
    """
    var st: list[int] = []
    var calls: list[int] = []
    var regs: list[int] = [0, 0, 0, 0, 0, 0, 0, 0]
    var mem: list[int] = []
    for i in range(256):
        mem.append(0)
    var pc = 0
    var steps = 0
    n = len(ops)
    while pc < n:
        op = ops[pc]
        ln = lns[pc]
        if steps >= 100000:
            print(f"runtime error at line {ln}: step limit exceeded")
            return 1
        if len(st) < needs(op):
            print(f"runtime error at line {ln}: stack underflow")
            return 1
        if op == "div" or op == "mod":
            if st[len(st) - 1] == 0:
                print(f"runtime error at line {ln}: division by zero")
                return 1
        if op == "peek" or op == "poke":
            a = st[len(st) - 1]
            if a < 0 or a > 255:
                print(f"runtime error at line {ln}: bad address {a}")
                return 1
        if op == "call" and len(calls) >= 256:
            print(f"runtime error at line {ln}: call stack overflow")
            return 1
        if op == "ret" and len(calls) == 0:
            print(f"runtime error at line {ln}: call stack empty")
            return 1
        steps += 1
        var nxt = pc + 1
        var stop = false
        match op:
            case "push":
                st.append(args[pc])
            case "pop":
                st.pop()
            case "dup":
                st.append(st[len(st) - 1])
            case "swap":
                b = st.pop().unwrap()
                a = st.pop().unwrap()
                st.append(b)
                st.append(a)
            case "over":
                st.append(st[len(st) - 2])
            case "add":
                b = st.pop().unwrap()
                a = st.pop().unwrap()
                st.append(a + b)
            case "sub":
                b = st.pop().unwrap()
                a = st.pop().unwrap()
                st.append(a - b)
            case "mul":
                b = st.pop().unwrap()
                a = st.pop().unwrap()
                st.append(a * b)
            case "div":
                b = st.pop().unwrap()
                a = st.pop().unwrap()
                st.append(a / b)
            case "mod":
                b = st.pop().unwrap()
                a = st.pop().unwrap()
                st.append(a % b)
            case "eq":
                b = st.pop().unwrap()
                a = st.pop().unwrap()
                st.append(1 if a == b else 0)
            case "lt":
                b = st.pop().unwrap()
                a = st.pop().unwrap()
                st.append(1 if a < b else 0)
            case "load":
                st.append(regs[args[pc]])
            case "store":
                regs[args[pc]] = st.pop().unwrap()
            case "peek":
                a = st.pop().unwrap()
                st.append(mem[a])
            case "poke":
                a = st.pop().unwrap()
                v = st.pop().unwrap()
                mem[a] = v
            case "jmp":
                nxt = args[pc]
            case "jz":
                v = st.pop().unwrap()
                if v == 0:
                    nxt = args[pc]
            case "jnz":
                v = st.pop().unwrap()
                if v != 0:
                    nxt = args[pc]
            case "call":
                calls.append(pc + 1)
                nxt = args[pc]
            case "ret":
                nxt = calls.pop().unwrap()
            case "print":
                v = st.pop().unwrap()
                print(v)
            case "halt":
                stop = true
            case _:
                pass
        if stop:
            break
        pc = nxt
    print(f"halted after {steps} steps")
    return 0


def main() -> int:
    """Assemble the program on stdin, then run it.

    returns: the exit code.
    """
    var text = read_file("/dev/stdin").unwrap_or("")
    var rows: list[list[str]] = []
    for l in text.split("\n"):
        rows.append(tokens(l))
    var labels: dict[str, int] = {}
    var cnt = 0
    for toks in rows:
        var i = 0
        while i < len(toks) and toks[i].ends_with(":"):
            name = toks[i].slice(0, len(toks[i]) - 1)
            if is_name(name) and not labels.contains(name):
                labels.set(name, cnt)
            i += 1
        if i < len(toks):
            cnt += 1
    var errs: list[str] = []
    var ops: list[str] = []
    var args: list[int] = []
    var lns: list[int] = []
    var seen: set[str] = set()
    for r in range(len(rows)):
        toks = rows[r]
        num = r + 1
        var i = 0
        while i < len(toks) and toks[i].ends_with(":"):
            name = toks[i].slice(0, len(toks[i]) - 1)
            if not is_name(name):
                errs.append(f"line {num}: bad label {toks[i]}")
            elif seen.contains(name):
                errs.append(f"line {num}: duplicate label {name}")
            else:
                seen.add(name)
            i += 1
        if i >= len(toks):
            continue
        m = toks[i]
        k = kind(m)
        var arg = 0
        if k < 0:
            errs.append(f"line {num}: unknown instruction {m}")
        else:
            need = 1 if k > 0 else 0
            nops = len(toks) - i - 1
            if nops < need:
                errs.append(f"line {num}: missing operand")
            elif nops > need:
                errs.append(f"line {num}: too many operands")
            elif need == 1:
                t = toks[i + 1]
                if k == 1:
                    if is_int(t):
                        arg = t.parse_int().unwrap()
                    else:
                        errs.append(f"line {num}: bad number {t}")
                elif k == 2:
                    ri = reg_index(t)
                    if ri < 0:
                        errs.append(f"line {num}: bad register {t}")
                    else:
                        arg = ri
                else:
                    if not is_name(t):
                        errs.append(f"line {num}: bad label {t}")
                    elif not labels.contains(t):
                        errs.append(f"line {num}: undefined label {t}")
                    else:
                        arg = labels.get(t).unwrap()
        ops.append(m)
        args.append(arg)
        lns.append(num)
    if len(errs) > 0:
        for e in errs:
            print(e)
        return 2
    return run(ops, args, lns)
```