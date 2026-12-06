Words like `a1`, `foo` and `SUM` (with no parenthesis) are now unparsable (`#PARSE`) instead of an invalid reference (`#REF`). Only a word shaped like uppercase letters followed by digits, such as `AA1`, `A100` or `A01`, can be an invalid reference. I haven't compiled or run this version.

```pat
"""Spreadsheet with integer formulas: set, clear and print cells, then dump every non-empty cell."""

CELLS = 2574

class Parser:
    """Tokens of one formula plus parse state.

    kinds: token kinds, 0 number, 1 word, 2 operator.
    nums: number values.
    words: word or operator text.
    pos: the current token.
    ok: false once the formula is unparsable.
    badref: true when an invalid reference was seen.
    ev: true to evaluate, false to only check and collect dependencies.
    deps: the cells the formula depends on.
    """
    kinds: list[int]
    nums: list[int]
    words: list[str]
    pos: int
    ok: bool
    badref: bool
    ev: bool
    deps: list[int]

def cellid(w: str) -> int:
    """Index of a cell name, row-major, or -1.

    w: the word.
    returns: the id or -1.
    """
    n = len(w)
    if n < 2 or n > 3:
        return -1
    c = w[0]
    if c < 'A' or c > 'Z':
        return -1
    d1 = w[1]
    if d1 < '1' or d1 > '9':
        return -1
    var row = int(d1) - 48
    if n == 3:
        d2 = w[2]
        if d2 < '0' or d2 > '9':
            return -1
        row = row * 10 + (int(d2) - 48)
    return (row - 1) * 26 + (int(c) - 65)

def is_letter(c: char) -> bool:
    """Whether c is an ASCII letter.

    c: the char.
    returns: the answer.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z')

def is_digit(c: char) -> bool:
    """Whether c is an ASCII digit.

    c: the char.
    returns: the answer.
    """
    return c >= '0' and c <= '9'

def is_op(c: char) -> bool:
    """Whether c is a formula operator char.

    c: the char.
    returns: the answer.
    """
    return c == '+' or c == '-' or c == '*' or c == '/' or c == '(' or c == ')' or c == ',' or c == ':'

def is_refshape(w: str) -> bool:
    """Whether a word is uppercase letters then digits.

    w: the word.
    returns: the answer.
    """
    n = len(w)
    var i = 0
    while i < n and w[i] >= 'A' and w[i] <= 'Z':
        i += 1
    if i == 0:
        return false
    j = i
    while i < n and is_digit(w[i]):
        i += 1
    return i > j and i == n

def tokenize(text: str) -> Parser:
    """Split a formula into tokens.

    text: the formula text.
    returns: a parser positioned at the start.
    """
    cs = list(text)
    var kinds: list[int] = []
    var nums: list[int] = []
    var words: list[str] = []
    var deps: list[int] = []
    var ok = true
    var i = 0
    n = len(cs)
    while i < n and ok:
        c = cs[i]
        if c == ' ':
            i += 1
        elif is_digit(c):
            var v = 0
            while i < n and is_digit(cs[i]):
                v = v * 10 + (int(cs[i]) - 48)
                i += 1
            kinds.append(0)
            nums.append(v)
            words.append("")
        elif is_letter(c):
            var w = ""
            while i < n and (is_letter(cs[i]) or is_digit(cs[i])):
                w += str(cs[i])
                i += 1
            kinds.append(1)
            nums.append(0)
            words.append(w)
        elif is_op(c):
            kinds.append(2)
            nums.append(0)
            words.append(str(c))
            i += 1
        else:
            ok = false
    return Parser(move kinds, move nums, move words, 0, ok, false, false, move deps)

def isop_at(p: Parser, off: int, s: str) -> bool:
    """Whether the token at pos+off is the operator s.

    p: the parser.
    off: offset from the current token.
    s: the operator text.
    returns: the answer.
    """
    k = p.pos + off
    if k >= len(p.kinds):
        return false
    return p.kinds[k] == 2 and p.words[k] == s

def isop(p: Parser, s: str) -> bool:
    """Whether the current token is the operator s.

    p: the parser.
    s: the operator text.
    returns: the answer.
    """
    return isop_at(p, 0, s)

def primary(p: var Parser, vals: list[int], errs: list[int]) -> (int, int):
    """Parse and evaluate a primary.

    p: the parser.
    vals: cell values.
    errs: cell error codes (5 means empty).
    returns: (value, error code).
    """
    if p.pos >= len(p.kinds):
        p.ok = false
        return (0, 0)
    k = p.kinds[p.pos]
    if k == 0:
        v = p.nums[p.pos]
        p.pos += 1
        return (v, 0)
    if k == 1:
        if isop_at(p, 1, "("):
            name = p.words[p.pos]
            if not (name == "SUM" or name == "MIN" or name == "MAX" or name == "COUNT"):
                p.ok = false
                return (0, 0)
            p.pos += 2
            var first = 0
            var items: list[int] = []
            var more = true
            while more and p.ok:
                if p.pos < len(p.kinds) and p.kinds[p.pos] == 1 and isop_at(p, 1, ":"):
                    if not is_refshape(p.words[p.pos]):
                        p.ok = false
                        return (0, 0)
                    a = cellid(p.words[p.pos])
                    p.pos += 2
                    if p.pos < len(p.kinds) and p.kinds[p.pos] == 1 and not isop_at(p, 1, "(") and is_refshape(p.words[p.pos]):
                        b = cellid(p.words[p.pos])
                        p.pos += 1
                        if a < 0 or b < 0:
                            p.badref = true
                        else:
                            r1 = min(a / 26, b / 26)
                            r2 = max(a / 26, b / 26)
                            c1 = min(a % 26, b % 26)
                            c2 = max(a % 26, b % 26)
                            for r in range(r1, r2 + 1):
                                for c in range(c1, c2 + 1):
                                    cid = r * 26 + c
                                    p.deps.append(cid)
                                    if p.ev:
                                        e = errs[cid]
                                        if e != 5:
                                            if e != 0:
                                                if first == 0:
                                                    first = e
                                            else:
                                                items.append(vals[cid])
                    else:
                        p.ok = false
                else:
                    x = expr(p, vals, errs)
                    if p.ev:
                        if x[1] != 0:
                            if first == 0:
                                first = x[1]
                        else:
                            items.append(x[0])
                if p.ok and isop(p, ","):
                    p.pos += 1
                else:
                    more = false
            if p.ok:
                if isop(p, ")"):
                    p.pos += 1
                else:
                    p.ok = false
            if not p.ok or not p.ev:
                return (0, 0)
            if first != 0:
                return (0, first)
            if name == "COUNT":
                return (len(items), 0)
            if len(items) == 0:
                return (0, 0)
            var acc = items[0]
            if name == "SUM":
                acc = 0
                for v in items:
                    acc += v
            elif name == "MIN":
                for v in items:
                    if v < acc:
                        acc = v
            else:
                for v in items:
                    if v > acc:
                        acc = v
            return (acc, 0)
        if not is_refshape(p.words[p.pos]):
            p.ok = false
            return (0, 0)
        cid = cellid(p.words[p.pos])
        p.pos += 1
        if cid < 0:
            p.badref = true
            return (0, 0)
        p.deps.append(cid)
        if p.ev:
            if errs[cid] == 5:
                return (0, 0)
            return (vals[cid], errs[cid])
        return (0, 0)
    if isop(p, "("):
        p.pos += 1
        r = expr(p, vals, errs)
        if p.ok and isop(p, ")"):
            p.pos += 1
        else:
            p.ok = false
        return r
    p.ok = false
    return (0, 0)

def unary(p: var Parser, vals: list[int], errs: list[int]) -> (int, int):
    """Parse and evaluate a unary expression.

    p: the parser.
    vals: cell values.
    errs: cell error codes.
    returns: (value, error code).
    """
    if isop(p, "-"):
        p.pos += 1
        r = unary(p, vals, errs)
        if p.ev and r[1] == 0:
            return (-r[0], 0)
        return r
    return primary(p, vals, errs)

def term(p: var Parser, vals: list[int], errs: list[int]) -> (int, int):
    """Parse and evaluate a term.

    p: the parser.
    vals: cell values.
    errs: cell error codes.
    returns: (value, error code).
    """
    var l = unary(p, vals, errs)
    while p.ok and (isop(p, "*") or isop(p, "/")):
        mul = isop(p, "*")
        p.pos += 1
        r = unary(p, vals, errs)
        if p.ev and l[1] == 0:
            if r[1] != 0:
                l = (0, r[1])
            elif mul:
                l = (l[0] * r[0], 0)
            elif r[0] == 0:
                l = (0, 4)
            else:
                l = (l[0] / r[0], 0)
    return l

def expr(p: var Parser, vals: list[int], errs: list[int]) -> (int, int):
    """Parse and evaluate an expression.

    p: the parser.
    vals: cell values.
    errs: cell error codes.
    returns: (value, error code).
    """
    var l = term(p, vals, errs)
    while p.ok and (isop(p, "+") or isop(p, "-")):
        plus = isop(p, "+")
        p.pos += 1
        r = term(p, vals, errs)
        if p.ev and l[1] == 0:
            if r[1] != 0:
                l = (0, r[1])
            elif plus:
                l = (l[0] + r[0], 0)
            else:
                l = (l[0] - r[0], 0)
    return l

def evalcell(text: str, vals: list[int], errs: list[int]) -> (int, int):
    """Evaluate one formula.

    text: the formula.
    vals: cell values.
    errs: cell error codes.
    returns: (value, error code).
    """
    var p = tokenize(text)
    p.ev = true
    return expr(p, vals, errs)

def recompute(texts: list[str], has: list[bool], vals: var list[int], errs: var list[int]):
    """Recompute every cell value.

    texts: formulas.
    has: which cells are non-empty.
    vals: output values.
    errs: output error codes (0 none, 1 parse, 2 ref, 3 cycle, 4 div0, 5 empty).
    """
    var deps: list[list[int]] = []
    var status: list[int] = []
    for i in range(CELLS):
        var dl: list[int] = []
        var s = 0
        if has[i]:
            var p = tokenize(texts[i])
            p.ev = false
            ignore = expr(p, vals, errs)
            if p.ok and p.pos != len(p.kinds):
                p.ok = false
            if not p.ok:
                s = 1
            elif p.badref:
                s = 2
            else:
                dl = p.deps.clone()
        deps.append(move dl)
        status.append(s)
    var outdeg = [len(deps[i]) for i in range(CELLS)]
    var rev: list[list[int]] = [[] for _ in range(CELLS)]
    for i in range(CELLS):
        for d in deps[i]:
            rev[d].append(i)
    var queue: list[int] = []
    for i in range(CELLS):
        vals[i] = 0
        errs[i] = 3 if has[i] else 5
        if outdeg[i] == 0:
            queue.append(i)
    var head = 0
    while head < len(queue):
        c = queue[head]
        head += 1
        if has[c]:
            if status[c] == 1:
                errs[c] = 1
            elif status[c] == 2:
                errs[c] = 2
            else:
                r = evalcell(texts[c], vals, errs)
                vals[c] = r[0]
                errs[c] = r[1]
        for q in rev[c]:
            outdeg[q] -= 1
            if outdeg[q] == 0:
                queue.append(q)

def cellname(i: int) -> str:
    """Name of a cell id.

    i: the id.
    returns: the name.
    """
    col = str(char(65 + i % 26))
    return f"{col}{i / 26 + 1}"

def valstr(vals: list[int], errs: list[int], i: int) -> str:
    """Text of a non-empty cell's value.

    vals: values.
    errs: error codes.
    i: the cell id.
    returns: the text.
    """
    e = errs[i]
    if e == 1:
        return "#PARSE"
    if e == 2:
        return "#REF"
    if e == 3:
        return "#CYCLE"
    if e == 4:
        return "#DIV0"
    return f"{vals[i]}"

def main() throws IoError:
    """Run the spreadsheet commands from stdin.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var texts: list[str] = [""  for _ in range(CELLS)]
    var has: list[bool] = [false for _ in range(CELLS)]
    var vals: list[int] = [0 for _ in range(CELLS)]
    var errs: list[int] = [5 for _ in range(CELLS)]
    var dirty = true
    var bad = 0
    for n, line in enumerate(lines, 1):
        cs = list(line)
        m = len(cs)
        var i = 0
        while i < m and cs[i] == ' ':
            i += 1
        var j = i
        while j < m and (is_letter(cs[j]) or is_digit(cs[j])):
            j += 1
        var setid = -1
        var k = j
        if j > i:
            w = line[i:j]
            cid = cellid(w)
            if cid >= 0:
                while k < m and cs[k] == ' ':
                    k += 1
                if k < m and cs[k] == '=':
                    setid = cid
        if setid >= 0:
            texts[setid] = line[k + 1:]
            has[setid] = true
            dirty = true
            continue
        toks = [t for t in line.split(" ") if t != ""]
        if len(toks) == 0:
            continue
        if len(toks) == 2 and cellid(toks[1]) >= 0 and toks[0] == "clear":
            cid = cellid(toks[1])
            has[cid] = false
            texts[cid] = ""
            dirty = true
        elif len(toks) == 2 and cellid(toks[1]) >= 0 and toks[0] == "print":
            cid = cellid(toks[1])
            if dirty:
                recompute(texts, has, vals, errs)
                dirty = false
            nm = cellname(cid)
            if has[cid]:
                vs = valstr(vals, errs, cid)
                print(f"{nm} {vs}")
            else:
                print(f"{nm} empty")
        else:
            print(f"line {n}: bad command")
            bad += 1
    if dirty:
        recompute(texts, has, vals, errs)
    print("---")
    for i in range(CELLS):
        if has[i]:
            nm = cellname(i)
            vs = valstr(vals, errs, i)
            print(f"{nm} {vs}")
    if bad > 0:
        exit(1)
```