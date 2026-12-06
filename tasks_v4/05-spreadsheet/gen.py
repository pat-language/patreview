import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref

rng = random.Random(505)
LO, HI = -2 ** 63, 2 ** 63 - 1
COLS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
GARBAGE = ["", "   ", "1 +", "(1", "1)", "* 2", "2 3", "SUM()", "SUM(A1:)", "SUM(:A2)", "A1:A2",
           "sum(A1)", "a1 + 1", "AVG(A1)", "1 % 2", "1.5", "=A1", "A1 A2", "SUM(A1:A2:A3)", "SUM(A1,)",
           "--", "foo", "SUM", "MAX(1 2)", "A 1", "2A1", "(A1:A2)", "COUNT(A1:A2) +", "1 + #", "-"]
BADREF = ["A0", "A100", "AA1", "A01", "Z100", "B000", "ZZ99"]


class Overflow(Exception):
    pass


def chk(v):
    if not LO <= v <= HI:
        raise Overflow()
    return v


def full_eval(sheet, t, memo):
    """Evaluate every subexpression, checking the 64-bit promise everywhere."""
    k = t[0]
    if k == "num":
        return chk(t[1])
    if k == "ref":
        return cell_val(sheet, t[1], memo)
    if k == "neg":
        v = full_eval(sheet, t[1], memo)
        return v if isinstance(v, str) else chk(-v)
    if k == "call":
        items = []
        for a in t[2]:
            if a[0] == "range":
                items += [cell_val(sheet, c, memo) for c in ref.range_cells(a[1], a[2]) if c in sheet.cells]
            else:
                items.append(full_eval(sheet, a, memo))
        chk(sum(abs(v) for v in items if not isinstance(v, str)))
        return sheet.eval(t, memo)
    a, b = full_eval(sheet, t[1], memo), full_eval(sheet, t[2], memo)
    if not isinstance(a, str) and not isinstance(b, str):
        if k == "/" and b != 0:
            chk(ref.tdiv(a, b))
        elif k != "/":
            chk({"+": a + b, "-": a - b, "*": a * b}[k])
    return sheet.eval(t, memo)


def cell_val(sheet, name, memo):
    if name not in sheet.cells:
        return 0
    if name not in memo:
        tree, err, _ = sheet.cells[name]
        memo[name] = err if err else full_eval(sheet, tree, memo)
    return memo[name]


def verify(sheet):
    """True when the 64-bit and chain-length promises hold for this state."""
    state, flag = {}, {}
    for c in sheet.cells:
        if c not in state:
            sheet.reaches_cycle(c, state, flag)
    memo, depth = {}, {}

    def d(c):
        if c not in depth:
            depth[c] = 1 + max([d(x) for x in sheet.cells[c][2] if x in sheet.cells] or [0])
        return depth[c]
    try:
        for c in sheet.cells:
            if not flag[c]:
                cell_val(sheet, c, memo)
                if d(c) > 40:
                    return False
    except Overflow:
        return False
    return True


def sp():
    return rng.choice(["", "", " ", " ", "  "])


def name(region):
    cols, rows = region
    return rng.choice(COLS[:cols]) + str(rng.randint(1, rows))


def num():
    r = rng.random()
    if r < 0.6:
        return str(rng.randint(0, 20))
    if r < 0.7:
        return "0" + str(rng.randint(0, 99))
    return str(rng.randint(0, 10 ** rng.randint(2, 6)))


def rng_range(region, big):
    cols, rows = region
    c1, c2 = rng.randrange(cols), rng.randrange(cols)
    r1 = rng.randint(1, rows)
    span = rows if big else 4
    r2 = max(1, min(rows, r1 + rng.randint(-span, span)))
    if not big:
        c2 = max(0, min(cols - 1, c1 + rng.randint(-2, 2)))
    return f"{COLS[c1]}{r1}{sp()}:{sp()}{COLS[c2]}{r2}"


def expr(region, depth, big=False):
    r = rng.random()
    if depth <= 0 or r < 0.25:
        return num() if rng.random() < 0.5 else name(region)
    if r < 0.6:
        op = rng.choice("+-+-*/")
        rhs = expr(region, depth - 1, big) if op != "*" or rng.random() < 0.3 else num()
        return f"{expr(region, depth - 1, big)}{sp()}{op}{sp()}{rhs}"
    if r < 0.7:
        return f"-{sp()}{expr(region, depth - 1, big)}"
    if r < 0.8:
        return f"({sp()}{expr(region, depth - 1, big)}{sp()})"
    f = rng.choice(["SUM", "SUM", "MIN", "MAX", "COUNT"])
    args = []
    for _ in range(rng.randint(1, 3)):
        args.append(rng_range(region, big and rng.random() < 0.2) if rng.random() < 0.6 else expr(region, depth - 2, big))
    return f"{f}{sp()}({sp()}{(sp() + ',' + sp()).join(args)}{sp()})"


def formula(region, depth, bad_rate, big=False):
    r = rng.random()
    if r < bad_rate:
        g = rng.random()
        if g < 0.4:
            return rng.choice(GARBAGE)
        e = expr(region, depth, big)
        if g < 0.7:
            return e + rng.choice(["+", " A0", ")", "(", " 1", "%", ":"]) if rng.random() < 0.5 else \
                rng.choice(["(", "*", ",", "x"]) + e
        return f"{e}{sp()}+{sp()}{rng.choice(BADREF)}"
    if r < bad_rate + 0.25:
        return num() if rng.random() < 0.8 else "-" + num()
    return expr(region, depth, big)


def script(n, region, depth, bad_rate, print_rate, big=False):
    sheet = ref.Sheet()
    out = []
    while len(out) < n:
        r = rng.random()
        if r < 0.03:
            out.append(rng.choice(["", "  ", "print", "print A0", "clear A1 A2", "PRINT A1", "show A1",
                                   "print a1", "print A1 2", "A100 = 3"]))
            continue
        if r < 0.03 + print_rate:
            out.append(f"{sp()}print {sp()}{name(region)}{sp()}")
            continue
        if r < 0.06 + print_rate:
            c = name(region)
            saved = sheet.cells.pop(c, None)
            if verify(sheet):
                out.append(f"clear {c}")
            elif saved:
                sheet.cells[c] = saved
            continue
        c = name(region)
        saved = sheet.cells.get(c)
        for _ in range(20):
            text = formula(region, depth, bad_rate, big)
            sheet.set(c, text)
            if verify(sheet):
                out.append(f"{sp()}{c}{sp()}={sp() if text[:1] != '=' else ''}{text}")
                break
        else:
            if saved:
                sheet.cells[c] = saved
            else:
                del sheet.cells[c]
    return "".join(l + "\n" for l in out)


def lines(ls):
    return "".join(l + "\n" for l in ls)


tests = [
    "",
    lines(["   ", "print A1", "A1=", "print A1", "clear A1", "print A1", "Z99 = 007", "A1 = -0", "B2 == 3",
           "b2 = 3", "B2 = 3 = 4", "print  B2  ", "clear B3", "  C3=   5  ", "print C3", "C3 = (C3"]),
    lines(["A1 = 7/2", "A2 = -7/2", "A3 = 7/-2", "A4 = -7/-2", "A5 = 0/-5", "A6 = 1/0", "A7 = 0/0",
           "A8 = 2-3-4", "A9 = 100/10/3", "A10 = 2+3*4", "A11 = -2*-3", "A12 = --5", "A13 = (1+2)*(3+4)",
           "A14 = 9223372036854775807", "A15 = -9223372036854775807 - 1", "A16 = 1 - - - 1",
           "A17 = 3 * -(2 + 1) / 2", "A18 = 15 / -4 * 4"]),
    lines([f"B{i} = {g}" for i, g in enumerate(GARBAGE, 1)] +
          [f"C{i} = {b} + 1" for i, b in enumerate(BADREF, 1)] +
          ["D1 = SUM(A1:A100)", "D2 = SUM(A0:A1) + (", "D3 = A1 +", "D4 = MAX(A1, B1) / (C1 + 0)",
           "D5 = COUNT(B1:C7)", "D6 = SUM(D6, 1 +)", "D7 = SUM(AA1:B2)"]),
    lines(["A1 = A1", "A2 = SUM(A1:A3)", "B1 = B2 + 1", "B2 = B3", "B3 = B1 * 0", "C1 = 1 / 0 + B2",
           "C2 = C1", "C3 = A100 + B1", "C4 = SUM(B1 +) + B2", "D1 = E1", "E1 = F1 + 1", "F1 = 5",
           "print D1", "F1 = D1", "print D1", "print C2", "clear F1", "print D1", "print E1",
           "G1 = MIN(G2:G5)", "G3 = MAX(G1:G1, 4)", "print G3", "clear G3", "G4 = MIN(G1, 2)",
           "H1 = H2 * 2", "H2 = H3 + #", "H3 = H1"]),
    lines(["A1 = 1", "B1 = A1 + 1", "C1 = 1/0", "D1 = A100", "E1 = 1 +", "A2 = B1 + C1 + D1 + E1",
           "B2 = E1 + D1 + C1", "C2 = SUM(E1:A1)", "D2 = SUM(A1:E1)", "E2 = MAX(D1, C1)",
           "A3 = -C1", "B3 = (D1) / 0", "C3 = 0 / 0 + E1", "D3 = MIN(F1:F9)", "E3 = MAX(F1:F9, -3)",
           "A4 = COUNT(F1:F9)", "B4 = COUNT(A1:E1, F1)", "C4 = SUM(C1:C1) + SUM(A3:A1)",
           "D4 = COUNT(B4:B4) * MIN(-5, A1:A1, 3)", "print A2", "print B2", "print C2", "print D2",
           "clear C1", "print A2", "print D2", "print C4"]),
    script(60, (5, 8), 3, 0.15, 0.15),
    script(400, (8, 20), 4, 0.08, 0.1),
    script(2500, (26, 99), 4, 0.04, 0.05, big=True),
    script(1500, (10, 30), 5, 0.05, 0.08, big=True),
]
emit(__file__, tests)
