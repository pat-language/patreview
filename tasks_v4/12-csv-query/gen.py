import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1212)
WORDS = ["apple", "Apple", "pear", "fig", "kiwi", "plum", "a", "ab", "abc", "b", "Zed", "zed", "x y",
         "10", "9", "-3", "", " ", "o'neil", "say \"hi\"", "a,b", "12a", "_", "MAX", "null"]
KW = ["SELECT", "WHERE", "GROUP", "BY", "ORDER", "ASC", "DESC", "LIMIT", "AND", "OR", "NOT",
      "COUNT", "SUM", "MIN", "MAX", "AVG"]


def kw(w):
    r = rng.random()
    return w if r < 0.7 else w.lower() if r < 0.9 else w.capitalize()


def field(v, force=False):
    if force or '"' in v or "," in v or rng.random() < 0.1:
        return '"' + v.replace('"', '""') + '"'
    return v


def table(cols, nrows, spec):
    """spec: per column, "int", "smallint", "text" or "mixed". Returns (header line, rows of values)."""
    rows = []
    for _ in range(nrows):
        row = []
        for s in spec:
            if s == "int":
                v = str(rng.randint(-1000, 1000))
                if rng.random() < 0.05:
                    v = "0" + v.lstrip("-") if not v.startswith("-") else "-0" + v[1:]
            elif s == "smallint":
                v = str(rng.randint(0, 5))
            elif s == "text":
                v = rng.choice(WORDS)
            else:
                v = str(rng.randint(-9, 9)) if rng.random() < 0.97 else rng.choice(["", "n/a", "1.5"])
            row.append(v)
        rows.append(row)
    return ",".join(cols), rows


def render(header, rows, queries):
    out = [header] + [",".join(field(v) for v in r) for r in rows] + ["---"] + queries
    return "".join(l + "\n" for l in out)


def types_of(cols, rows):
    import re
    return {c: "integer" if all(re.fullmatch(r"-?[0-9]+", r[i]) for r in rows) else "text"
            for i, c in enumerate(cols)}


def lit(t, rows, cols, c):
    i = cols.index(c) if c in cols else None
    if t == "integer":
        v = rng.choice(rows)[i] if i is not None and rows else ""
        if v.lstrip("-").isdigit() and rng.random() < 0.6:
            return str(int(v))
        return str(rng.randint(-20, 20))
    v = rng.choice(rows)[i] if i is not None and rows and rng.random() < 0.6 else rng.choice(WORDS)
    return "'" + v.replace("'", "''") + "'"


def cond(cols, types, rows, depth, err):
    r = rng.random()
    if depth > 0 and r < 0.25:
        return f"{cond(cols, types, rows, depth - 1, err)} {kw(rng.choice(['AND', 'OR']))} {cond(cols, types, rows, depth - 1, err)}"
    if depth > 0 and r < 0.33:
        return f"{kw('NOT')} {cond(cols, types, rows, depth - 1, err)}"
    if depth > 0 and r < 0.43:
        return f"({rng.choice(['', ' '])}{cond(cols, types, rows, depth - 1, err)}{rng.choice(['', ' '])})"
    c = rng.choice(cols)
    t = types[c]
    if rng.random() < err:
        t = "text" if t == "integer" else "integer"
    op = rng.choice(["=", "!=", "<", "<=", ">", ">="])
    sp = rng.choice(["", " "])
    if rng.random() < 0.1:
        c2 = rng.choice([x for x in cols if types[x] == types[c]] or [c])
        return f"{c}{sp}{op}{sp}{c2}"
    if rng.random() < 0.15:
        return f"{lit(t, rows, cols, c)}{sp}{op}{sp}{c}"
    return f"{c}{sp}{op}{sp}{lit(t, rows, cols, c)}"


def agg(cols, types, err):
    ints = [c for c in cols if types[c] == "integer"]
    f = rng.choice(["COUNT", "SUM", "MIN", "MAX", "AVG", "AVG", "SUM"])
    if f == "COUNT":
        return f"{kw('COUNT')}(*)"
    pool = cols if f in ("MIN", "MAX") or rng.random() < err or not ints else ints
    return f"{kw(f)}({rng.choice(pool)})"


def query(cols, types, rows, err):
    grouped = rng.random() < 0.45
    gcol = rng.choice(cols) if grouped and rng.random() < 0.8 else None
    items = []
    for _ in range(rng.randint(1, 4)):
        if grouped:
            items.append(gcol if gcol and rng.random() < 0.3 else agg(cols, types, err))
        else:
            items.append(rng.choice(cols))
    if grouped and rng.random() < err:
        items.insert(rng.randrange(len(items) + 1), rng.choice(cols))
    q = f"{kw('SELECT')} " + rng.choice([", ", ","]).join(items)
    if rng.random() < 0.6:
        q += f" {kw('WHERE')} " + cond(cols, types, rows, rng.randint(0, 3), err)
    if gcol:
        q += f" {kw('GROUP')} {kw('BY')} {gcol}"
    if rng.random() < 0.6:
        keys = []
        for _ in range(rng.randint(1, 3)):
            k = (gcol if gcol and rng.random() < 0.4 else agg(cols, types, err)) if grouped else rng.choice(cols)
            keys.append(k + rng.choice(["", "", f" {kw('ASC')}", f" {kw('DESC')}"]))
        q += f" {kw('ORDER')} {kw('BY')} " + ", ".join(keys)
    if rng.random() < 0.3:
        q += f" {kw('LIMIT')} {rng.randint(0, 6)}"
    if rng.random() < err:
        q = mutate(q, cols)
    return q


def mutate(q, cols):
    toks = q.split(" ")
    r = rng.random()
    if r < 0.3:
        del toks[rng.randrange(len(toks))]
    elif r < 0.5:
        toks.insert(rng.randrange(len(toks) + 1), rng.choice(KW + [",", "(", ")", "*", "5", "'s'", "=", "-1"]))
    elif r < 0.65:
        toks.insert(rng.randrange(len(toks) + 1), rng.choice(["!", "#", "a.b", "'open", "<>", "==", "- 1", ";"]))
    elif r < 0.85:
        toks[rng.randrange(len(toks))] = rng.choice(["zz", "Name", "FROM", "t"])
    else:
        toks = toks[:rng.randrange(1, len(toks) + 1)]
    return " ".join(toks)


def random_test(cols, spec, nrows, nq, err):
    header, rows = table(cols, nrows, spec)
    types = types_of(cols, rows)
    for c in cols:
        if types[c] == "integer":
            assert 1000 * sum(abs(int(r[cols.index(c)])) for r in rows) < 2 ** 63
    qs = [query(cols, types, rows, err) for _ in range(nq)]
    if rng.random() < 0.5:
        qs.insert(rng.randrange(len(qs)), rng.choice(["", "   "]))
    return render(header, rows, qs)


def lines(ls):
    return "".join(l + "\n" for l in ls)


SMALL = lines(["k,name,v,w", "1,apple,10,3", "2,pear,-4,0", "3,\"a,b\",7,-2", "4,fig,10,", "5,,0,8", "---"])
tests = [
    "",
    lines(["a,b,c", "1,2,3", '"x""y",2,3', '"ab"c,1,2', "1,2", "---", "SELECT a"]),
    lines(["id,Count,x", "1,2", "SELECT id"]),
    SMALL + lines([
        "SELECT", "SELECT k,", "SELECT k v", "select k from t", "SELECT COUNT(k)", "SELECT SUM(*)",
        "SELECT k WHERE", "SELECT k WHERE v", "SELECT k WHERE v = = 1", "SELECT k WHERE (v = 1",
        "SELECT k WHERE v = 1) ", "SELECT k WHERE NOT", "SELECT k GROUP k", "SELECT k ORDER BY",
        "SELECT k ORDER BY v ASC DESC", "SELECT k LIMIT", "SELECT k LIMIT -0", "SELECT k LIMIT 1 2",
        "SELECT k LIMIT x", "SELECT k WHERE v == 1", "SELECT k WHERE v <> 1", "SELECT k WHERE v = - 1",
        "SELECT k WHERE name = 'abc", "SELECT k WHERE name = 'it''s' AND ;", "SELECT k; ",
        "SELECT k WHERE v=1#", "SELECT 1", "SELECT 'x'", "SELECT k WHERE 1 = 1 ORDER BY k LIMIT 3",
        "SELECT k WHERE NOT NOT (v > 0 AND (w < 5 OR k = 5)) ORDER BY w DESC", "SELECT k,k,k LIMIT 2",
        "SELECT k WHERE v >= -4 AND v<=7", "SELECT max(k), Min(k), count(*) WHERE k!=3",
        "SELECT k WHERE name = '' OR name = 'a,b'", "SELECT k WHERE (v = 10) WHERE w = 1",
        "SELECT k ORDER BY v, k DESC", "SELECT k WHERE v = 10 OR v = 7 AND k = 1",
        "SELECT k WHERE (v = 10 OR v = 7) AND k = 1", "SELECT k WHERE 'b' > 'a,b'",
    ]),
    SMALL + lines([
        "SELECT zz", "SELECT k, zz, yy", "SELECT SUM(name)", "SELECT AVG(name), SUM(zz)",
        "SELECT SUM(w)", "SELECT k WHERE v = 'x'", "SELECT k WHERE 'x' = v", "SELECT k WHERE name < 3",
        "SELECT k WHERE zz = 3", "SELECT k WHERE 3 = zz", "SELECT k WHERE 1 = 'a'", "SELECT k WHERE v = name",
        "SELECT k, COUNT(*)", "SELECT COUNT(*), k", "SELECT COUNT(*) ORDER BY k", "SELECT k ORDER BY COUNT(*)",
        "SELECT name, SUM(v) GROUP BY k", "SELECT k GROUP BY zz", "SELECT zz GROUP BY k",
        "SELECT SUM(name) WHERE v = 'q' GROUP BY zz", "SELECT k WHERE v = 'q' AND name = 1 GROUP BY name",
        "SELECT K", "SELECT Name", "SELECT k GROUP BY k ORDER BY v", "SELECT k GROUP BY k ORDER BY MIN(name)",
        "SELECT MIN(name), MAX(name), MIN(w), MAX(w) GROUP BY v", "SELECT v, AVG(k) GROUP BY v ORDER BY AVG(k) DESC",
    ]),
    lines(["g,x,t", "a,1,p", "b,2,q", "a,2,r", "c,-1,s", "b,1,t", "a,2,u", "d,-2,v", "d,1,w", "c,-2,x",
           "e,5,\"\"", "e,0,y", "e,0,z", "---",
           "SELECT g, AVG(x), COUNT(*), SUM(x) GROUP BY g",
           "SELECT g, AVG(x) GROUP BY g ORDER BY AVG(x)", "SELECT g, AVG(x) GROUP BY g ORDER BY AVG(x) DESC",
           "SELECT g GROUP BY g ORDER BY COUNT(*) DESC, g DESC", "SELECT AVG(x) WHERE g = 'c' OR g = 'd'",
           "SELECT AVG(x) WHERE x < 0", "SELECT AVG(x) WHERE x = 1 OR x = 2 OR g = 'c'",
           "SELECT AVG(x), MIN(t), MAX(t) WHERE g = 'zz'", "SELECT SUM(x), COUNT(*) WHERE g = 'zz'",
           "SELECT g, COUNT(*) WHERE g = 'zz' GROUP BY g", "SELECT x ORDER BY x", "SELECT x, t ORDER BY x DESC",
           "SELECT t WHERE t < 'q' ORDER BY t DESC LIMIT 3", "SELECT g, MIN(t) GROUP BY g ORDER BY MIN(t) DESC",
           "SELECT x, g ORDER BY x, g DESC", "SELECT x GROUP BY x ORDER BY SUM(x)"]),
    lines(["a,b", "---", "SELECT a, b", "SELECT SUM(a), AVG(b), COUNT(*), MAX(a)", "SELECT a WHERE b = 'x'",
           "SELECT a GROUP BY b", "", "SELECT a WHERE a > 0 ORDER BY b"]),
    random_test(["id", "name", "qty", "lvl", "mix"], ["int", "text", "int", "smallint", "mixed"], 30, 60, 0.15),
    random_test(["c1", "c2", "c3", "c4", "c5", "c6"], ["smallint", "int", "text", "text", "smallint", "int"],
                400, 300, 0.08),
    random_test(["region", "store", "units", "price", "day", "note"],
                ["smallint", "smallint", "int", "int", "smallint", "text"], 2500, 120, 0.05),
]
emit(__file__, tests)
