import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit
import importlib.util

rng = random.Random(202)
HERE = os.path.dirname(os.path.abspath(__file__))

# The reference, instrumented: every arithmetic result must fit in 64 bits (the statement's promise).
spec = importlib.util.spec_from_file_location("asmref", os.path.join(HERE, "ref.py"))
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


def fits(text):
    """True when the program's run (or its assembly errors) keeps every value within 64 bits."""
    lines = text.split("\n")[:-1]
    program, errors = ref.assemble(lines)
    if errors:
        return True
    try:
        ref.run(program, [])
    except Overflow:
        return False
    return True


def lines(ls):
    return "".join(l + "\n" for l in ls)


def ind(label=""):
    return (label + ":").ljust(rng.choice([8, 9, 10])) if label else " " * rng.choice([0, 2, 8])


class Prog:
    def __init__(self):
        self.out = []
        self.n = 0

    def label(self):
        self.n += 1
        return f"L{self.n}"

    def emit(self, ins, label=""):
        comment = rng.choice(["", "", "", "", "  ; " + rng.choice(["step", "loop", "x = y", "tmp"])])
        self.out.append(ind(label) + ins + comment)


def body(p, funcs, depth_budget):
    """Random straight-line code with a tracked stack depth; leaves the stack as it found it."""
    depth = 0
    for _ in range(rng.randint(3, 14)):
        r = rng.random()
        if depth < 2 or r < 0.25:
            choice = rng.random()
            if choice < 0.5:
                p.emit(f"push {rng.choice([rng.randint(-9, 9), rng.randint(-1000, 1000)])}")
            elif choice < 0.8:
                p.emit(f"load r{rng.randint(0, 7)}")
            else:
                p.emit(f"push {rng.randint(0, 255)}")
                p.emit("peek")
            depth += 1
        elif r < 0.55:
            op = rng.choice(["add", "sub", "mul", "add", "sub", "eq", "lt"])
            p.emit(op)
            depth -= 1
        elif r < 0.62:
            p.emit(f"push {rng.choice([7, 13, 97, 1000, -5])}")
            p.emit(rng.choice(["div", "mod"]))
        elif r < 0.7:
            p.emit(rng.choice(["swap", "over", "dup"]))
            depth += 0 if p.out[-1].split(";")[0].strip().endswith("swap") else 1
        elif r < 0.78:
            p.emit(f"store r{rng.randint(0, 5)}")
            depth -= 1
        elif r < 0.84:
            p.emit(f"push {rng.randint(0, 255)}")
            p.emit("poke")
            depth -= 1
        elif r < 0.92 and funcs:
            p.emit(f"call {rng.choice(funcs)}")
        else:
            p.emit("print")
            depth -= 1
    while depth > 0:
        p.emit(rng.choice(["print", "pop", "store r5"]))
        depth -= 1


def program(nblocks, nfuncs, error=None):
    p = Prog()
    funcs = [f"f{i}" for i in range(nfuncs)]
    for _ in range(nblocks):
        if rng.random() < 0.6:
            reg = rng.randint(6, 7)
            start = p.label()
            p.emit(f"push {rng.randint(1, 12)}")
            p.emit(f"store r{reg}")
            p.out.append(start + ":")
            body(p, funcs, 0)
            if error == "loopdiv" and rng.random() < 0.5:
                p.emit("push 1000")
                p.emit(f"load r{reg}")
                p.emit(f"push {rng.randint(1, 3)}")
                p.emit("sub")
                p.emit("div")
                p.emit("print")
                error = None
            p.emit(f"load r{reg}")
            p.emit("push 1")
            p.emit("sub")
            p.emit("dup")
            p.emit(f"store r{reg}")
            p.emit(f"jnz {start}")
        else:
            body(p, funcs, 0)
    if error == "underflow":
        p.emit("push 1")
        p.emit("add")
    elif error == "address":
        if rng.random() < 0.5:
            p.emit(f"push {rng.randint(-9, 9)}")
            p.emit(f"push {rng.choice([-1, 256, 1000, -300])}")
            p.emit("poke")
        else:
            p.emit(f"push {rng.choice([-1, 256, 1000, -300])}")
            p.emit("peek")
    elif error == "ret":
        p.emit("ret")
    elif error == "loopdiv":
        p.emit("push 0")
        p.emit("dup")
        p.emit("mod")
    elif error == "jmpend":
        p.emit("jmp the_end")
    else:
        p.emit("halt")
    for f in funcs:
        p.out.append(f"{f}:")
        # a function takes one value and returns one value
        p.emit(f"push {rng.randint(-50, 50)}")
        p.emit(rng.choice(["add", "sub", "mul"]))
        p.emit(f"push {rng.choice([1000003, 9973, 65536])}")
        p.emit("mod")
        p.emit("ret")
    p.out.append("the_end:  ; nothing after this")
    return lines(p.out)


def good(*args, **kw):
    for _ in range(1000):
        text = program(*args, **kw)
        if fits(text):
            return text
    raise SystemExit("cannot draw a program within 64 bits")


BAD_LINES = [
    "push", "push 1 2", "push x", "push 1.5", "push --3", "push 1234567890123456789", "push +4",
    "load r8", "load R1", "store", "store r1 r2", "store r", "add 1", "jmp", "jmp 1abc",
    "jmp a:", "jz undefined_here", "call nope", "Halt", "print it", "nop", "1x: halt",
    ": pop", "a:b: pop", "x: x: pop", "ret ret",
]


def assembly_errors(n):
    out, defined = [], []
    for i in range(n):
        r = rng.random()
        if r < 0.07:
            out.append(rng.choice(BAD_LINES))
        elif r < 0.12 and defined:
            out.append(f"{rng.choice(defined)}: push 1")
        elif r < 0.2:
            name = f"lab{i}"
            defined.append(name)
            out.append(f"{name}:" + rng.choice(["", " pop", "  ; here"]))
        elif r < 0.3:
            target = rng.choice(defined + ["later_label", "zz"]) if defined else "later_label"
            out.append(f"  {rng.choice(['jmp', 'jz', 'jnz', 'call'])} {target}")
        else:
            out.append("  " + rng.choice(["push 3", "add", "load r3", "store r0", "print", "dup", "swap", "  ", ""]))
    out.append("later_label: halt")
    return lines(out)


hand_semantics = lines([
    "; labels, memory edges, division signs",
    "    jmp go",
    "skip:",
    "    push 999",
    "    print",
    "go: a: b:",
    "    push -7",
    "    push 2",
    "    div",
    "    print",
    "    push 7",
    "    push -2",
    "    mod",
    "    print",
    "    push -0",
    "    push 007",
    "    over",
    "    print",
    "    print",
    "    print",
    "    push 41",
    "    push 255",
    "    poke",
    "    push 255",
    "    peek",
    "    push 0",
    "    peek",
    "    lt",
    "    print",
    "    push 5",
    "    store r7",
    "    load r0",
    "    load r7",
    "    eq",
    "    print",
    "    call sub",
    "    jz end",
    "    push 1",
    "    print",
    "end:",
    "  ; no halt: falls into sub",
    "sub: push 0",
    "    ret",
])

# exactly 100000 steps: 3 setup steps, then 19999 iterations of 5 steps... computed below
def exact_steps(extra_halt):
    # setup: push N, store r0 (2 steps); loop: load r0, push 1, sub, dup, store r0, jnz (6 steps)
    # with N iterations: 2 + 6N steps, then `pop`-free fall-through; pad with pushes to reach 100000.
    n = 16666  # 2 + 6 * 16666 = 99998
    out = [f"push {n}", "store r0", "top: load r0", "push 1", "sub", "dup", "store r0", "jnz top",
           "push 1", "pop"]
    if extra_halt:
        out.append("halt  ; step 100001")
    return lines(out)


recursion = lines([
    "    push 0",
    "    store r1",
    "deep: load r1",
    "    push 1",
    "    add",
    "    dup",
    "    store r1",
    "    push 100",
    "    mod",
    "    jnz skip",
    "    load r1",
    "    print",
    "skip: call deep",
])

tests = [
    "",
    hand_semantics,
    exact_steps(False),
    exact_steps(True),
    recursion,
    assembly_errors(400),
    good(6, 2, error="jmpend"),
    good(400, 12, error="underflow"),
    good(20, 3, error="address"),
    good(30, 4, error="loopdiv"),
]
emit(__file__, tests)
