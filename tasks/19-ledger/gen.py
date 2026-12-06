import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1919)
BAD = ["open", "open a b", "deposit a", "deposit a 1", "deposit a 1.0", "deposit a 1.000", "deposit a -1.00",
       "deposit a +1.00", "deposit a .50", "deposit a 0.00", "withdraw a 00.00", "transfer a b",
       "Deposit a 1.00", "balance", "balance a-b 1.00", "open a-b", "close a", "deposit a 1,00", "x"]


def amount(maxunits):
    r = rng.random()
    if r < 0.1:
        return f"0.{rng.randint(1, 99):02d}"
    if r < 0.15:
        return f"0{rng.randint(1, 99)}.{rng.randint(0, 99):02d}"
    return f"{rng.randint(1, maxunits)}.{rng.randint(0, 99):02d}"


def sp():
    return " " * rng.choice([1, 1, 1, 2])


def script(n, names, maxunits, bad_rate):
    out = []
    for _ in range(n):
        r = rng.random()
        a, b = rng.choice(names), rng.choice(names)
        if r < bad_rate:
            out.append(rng.choice(BAD))
        elif r < bad_rate + 0.1:
            out.append(f"open{sp()}{a}")
        elif r < bad_rate + 0.4:
            out.append(f"deposit{sp()}{a}{sp()}{amount(maxunits)}")
        elif r < bad_rate + 0.6:
            out.append(f"withdraw{sp()}{a}{sp()}{amount(maxunits // 2)}")
        elif r < bad_rate + 0.85:
            out.append(f"transfer{sp()}{a}{sp()}{b}{sp()}{amount(maxunits // 2)}")
        elif r < bad_rate + 0.98:
            out.append(f"balance{sp()}{a}")
        else:
            out.append(rng.choice(["", "   "]))
    return "".join(l + "\n" for l in out)


tests = [
    "",
    "\n  \n",
    "open z\n",
    "balance nobody\nopen a\nopen b\nopen a\n",
    "open a\nopen b\ndeposit a 10.00\nwithdraw a 10.00\nwithdraw a 0.01\ntransfer a b 0.01\n"
    "transfer c d 1.00\ntransfer a d 1.00\ntransfer d a 1.00\ntransfer a a 5.00\ntransfer b b 1.00\nbalance a\n",
    "open a\n" + "".join(l + "\n" for l in BAD),
    "open Zed\nopen _x\nopen 9\nopen alice\ndeposit 9 1234567.89\ndeposit alice 0.05\nbalance 9\nbalance alice\n",
    script(200, ["a", "b", "c", "D", "e_1"], 100, 0.05),
    script(3000, [f"acc{i}" for i in range(40)], 10000, 0.02),
    script(40000, [f"u{i}" for i in range(500)] + ["Bank", "bank", "_"], 1000000, 0.01),
]
emit(__file__, tests)
