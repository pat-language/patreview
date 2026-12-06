import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(707)


def sp():
    return " " * rng.choice([1, 1, 1, 2])


def customers(n, tmax_step, smax, pmax, vip_rate, start=0, prefix="c"):
    out, t = [], start
    for i in range(n):
        t += rng.choice([0] * 3 + list(range(1, tmax_step + 1)))
        cls = "vip" if rng.random() < vip_rate else "reg"
        line = sp().join([str(t) if rng.random() > 0.03 else f"0{t}", f"{prefix}{i}", str(rng.randint(1, smax)), cls,
                          str(rng.randint(1, pmax))])
        if rng.random() < 0.05:
            line = " " + line + " "
        out.append(line)
    return out


def text(header, lines):
    return "".join(l + "\n" for l in [header] + lines)


base = customers(12, 3, 6, 8, 0.3)
t3 = base[:8] + ["0 c2 1 reg 1"] + base[8:]  # duplicate id that is also unsorted: duplicate wins
t4 = customers(20, 3, 6, 8, 0.3)
t4 = t4[:15] + ["0 late 1 reg 1", "x"] + t4[15:]
t5 = customers(6, 2, 4, 5, 0.5)
t5 = t5[:3] + ["3 ab 0 reg 1"] + ["0 zz 1 reg 1"] + t5[3:]  # service 0: bad fields

tests = [
    "",
    # 8 served, total wait 1: mean 0.125 rounds to 0.13; abandonment at the instant a counter frees
    "counters R\n0 a 1 reg 5\n0 b 1 reg 5\n9 c 1 reg 1\n9 d 1 reg 1\n"
    "10 e 1 reg 1\n20 f 1 vip 1\n30 g 1 reg 1\n40 h 1 reg 1\n50 i 2 vip 1\n",
    text("counters RVR", t3),
    text("counters R", t4),
    text("counters RV", t5),
    text("counters VV", customers(25, 2, 5, 6, 0.5)),
    text("counters RVRV", customers(60, 1, 4, 3, 0.4)),
    text("counters RRV", customers(300, 4, 12, 15, 0.25)),
    text("counters RRVRR", customers(6000, 3, 15, 30, 0.2)),
    text("counters VRV", customers(3000, 2, 9, 400, 0.35)),
]
emit(__file__, tests)
