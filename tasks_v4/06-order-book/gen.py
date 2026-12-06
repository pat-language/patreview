import os, random, subprocess, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(606)
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref.py")
BAD = ["BUY", "BUY a 1", "BUY a 1 2 3", "SELL a -1 5", "SELL a 1 -5", "BUY a+ 1 1", "buy a 1 1",
       "MARKET a 1", "MARKET BUY a", "MARKET BUY a 1 1", "MARKET HOLD a 1", "CANCEL", "CANCEL a b",
       "MODIFY a 1", "PRINT x", "print", "BUY a 1234567890 1", "SELL a 1 0000000001", "BUY a 1.5 1",
       "SELL a 1 1e3", "MODIFY a 1 2 3", "BUY a-b 1 1", "TRADE a 1 1", "MARKET  SELL"]


def sp():
    return " " * rng.choice([1, 1, 1, 2])


def num(v):
    s = str(v)
    return "0" * rng.randint(1, 2) + s if rng.random() < 0.05 and len(s) < 8 else s


def script(n, mid, spread, maxq, rates):
    """rates: (bad, market, cancel, modify, print) probabilities; the rest are limit orders."""
    bad, market, cancel, modify, prnt = rates
    out, used, nxt = [], [], [0]

    def fresh():
        if used and rng.random() < 0.03:
            return rng.choice(used)
        nxt[0] += 1
        i = rng.choice(["o", "O", "x_", ""]) + str(nxt[0])
        used.append(i)
        return i

    def known():
        return rng.choice(used) if used and rng.random() < 0.9 else "zz" + str(rng.randint(0, 9))

    def qty():
        return 0 if rng.random() < 0.01 else rng.randint(1, maxq)

    def price(side):
        if rng.random() < 0.005:
            return 0
        off = rng.randint(-spread, spread)
        return max(1, mid + (off if side == "BUY" else -off) - spread // 3 * (1 if side == "BUY" else -1))

    for _ in range(n):
        r = rng.random()
        side = rng.choice(["BUY", "SELL"])
        if r < bad:
            out.append(rng.choice(BAD + ["", "  "]))
        elif r < bad + market:
            out.append(f"MARKET{sp()}{side}{sp()}{fresh()}{sp()}{num(qty())}")
        elif r < bad + market + cancel:
            out.append(f"CANCEL{sp()}{known()}")
        elif r < bad + market + cancel + modify:
            out.append(f"MODIFY{sp()}{known()}{sp()}{num(qty())}{sp()}{num(price(side))}")
        elif r < bad + market + cancel + modify + prnt:
            out.append(rng.choice(["PRINT", " PRINT ", "PRINT"]))
        else:
            out.append(f"{rng.choice(['', ' '])}{side}{sp()}{fresh()}{sp()}{num(qty())}{sp()}{num(price(side))}")
    return "".join(l + "\n" for l in out)


def lines(ls):
    return "".join(l + "\n" for l in ls)


tests = [
    "",
    lines(["PRINT", "", "   "] + BAD + ["PRINT"]),
    lines(["BUY a 0 0", "BUY a 5 0", "BUY a 5 10", "BUY a 0 10", "SELL a 5 0", "MARKET SELL a 0",
           "MARKET SELL a 2", "MODIFY a 0 0", "MODIFY q 1 0", "MODIFY q 1 5", "CANCEL q", "CANCEL a",
           "MODIFY a 2 10", "BUY A 1 999999999", "SELL A 1 1", "SELL A1 000000001 000000007",
           "MARKET BUY A1 1", "MARKET BUY z 999999999", "CANCEL z", "BUY z 1 1", "PRINT"]),
    lines(["BUY b1 10 100", "BUY b2 10 100", "BUY b3 10 100", "BUY b4 10 101", "MODIFY b1 4 100",
           "MODIFY b2 10 100", "PRINT", "MODIFY b2 11 100", "MODIFY b3 10 99", "MODIFY b3 10 100", "PRINT",
           "SELL s1 25 100", "PRINT", "MODIFY b3 5 101", "SELL s2 3 98", "MODIFY s2 3 100",
           "BUY b5 1 100", "PRINT", "SELL s3 4 102", "SELL s4 4 103", "MODIFY s4 4 99", "MODIFY s3 6 90",
           "PRINT", "MODIFY s3 1 90", "CANCEL b1", "CANCEL b1"]),
    lines(["SELL a 5 105", "SELL b 5 104", "SELL c 5 103", "SELL d 5 103", "SELL e 5 110",
           "BUY s 1 1", "BUY t 2 2", "MARKET BUY m 23", "PRINT", "MARKET BUY n 10", "MARKET SELL o 1",
           "MARKET SELL p 5", "PRINT", "BUY self 3 50", "SELL self2 3 40", "SELL q 7 45", "BUY q2 10 46",
           "BUY q 1 1"]),
    script(40, 100, 4, 10, (0.08, 0.08, 0.1, 0.1, 0.1)),
    script(300, 500, 10, 50, (0.03, 0.05, 0.1, 0.1, 0.05)),
    script(3000, 1000, 25, 1000, (0.02, 0.05, 0.12, 0.1, 0.01)),
    script(50000, 100000, 60, 500, (0.005, 0.03, 0.15, 0.12, 0.0005)),
    script(20000, 900000, 5, 900000, (0.01, 0.05, 0.1, 0.1, 0.001)),
]
for t in tests:
    out = subprocess.run([sys.executable, REF], input=t.encode(), capture_output=True).stdout.decode()
    assert int(out.split()[-1]) < 2 ** 63
emit(__file__, tests)
