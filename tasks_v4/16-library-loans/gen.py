import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref

rng = random.Random(1616)
BAD = ["borrow 5 ann", "borrow ann B1", "borrow 5 Ann B1", "borrow 5 ann b1", "Borrow 5 ann B1",
       "pay 5 ann 1", "pay 5 ann 1.5", "pay 5 ann 0.00", "pay 5 ann -1.00", "pay 5 ann 12345678.00",
       "join 5", "join 5 ann 0", "join 5 ann 2 3", "join 5 ann x", "addbook 5 B1", "addbook 5 B1 0",
       "addbook 5 b1 2", "report", "report 5 x", "return 5 ann B1 extra", "renew -5 ann B1",
       "reserve 1234567890 ann B1", "lend 5 ann B1", "report 5.0", "join 5 an1", "addbook 5 B_1 1"]


def sp():
    return " " * rng.choice([1, 1, 1, 2])


def fmt(day):
    return str(day) if rng.random() > 0.03 else "0" + str(day)


def script(n, members, books, copies, bad_rate=0.02, back_rate=0.01, jump_rate=0.01,
           report_rate=0.01, step=0.2):
    """Random commands, steered by the reference's own state so that most of them succeed."""
    lib = ref.Library()
    lines, day = [], 0

    def add(line):
        lines.append(line)
        lib.process(len(lines), line)

    for b in books:
        add(f"addbook {day} {b} {rng.randint(1, copies)}")
    for m in members:
        add(f"join {day} {m}{rng.choice(['', '', ' 1', ' 2', ' 4', ' 05'])}")
    for _ in range(n):
        r = rng.random()
        if rng.random() < jump_rate:
            day += rng.randint(5, 30)
        elif rng.random() < step:
            day += rng.choice([1, 1, 2])
        m, b = rng.choice(members), rng.choice(books)
        mem = lib.members.get(m)
        loans = sorted((x, c) for x in lib.members for c in lib.members[x].loans)
        d = fmt(day)
        if r < bad_rate:
            add(rng.choice(BAD))
        elif r < bad_rate + back_rate:
            add(sp().join(["borrow", str(max(0, lib.today - rng.randint(1, 5))), m, b]))
        elif r < bad_rate + back_rate + report_rate:
            add(f"report{sp()}{d}")
        elif r < 0.30:
            aside = sorted((x, c) for c in lib.books for x in lib.books[c].aside)
            if aside and rng.random() < 0.6:
                m, b = rng.choice(aside)
            add(sp().join(["borrow", d, m, b]))
        elif r < 0.50:
            if loans and rng.random() < 0.9:
                m, b = rng.choice(loans)
            add(sp().join(["return", d, m, b]))
        elif r < 0.66:
            empty = [c for c in books if c in lib.books and lib.books[c].shelf == 0]
            free = [x for x in members if x in lib.members and lib.members[x].owed < 300]
            if empty and free and rng.random() < 0.85:
                m, b = rng.choice(free), rng.choice(empty)
            add(sp().join(["reserve", d, m, b]))
        elif r < 0.78:
            if loans and rng.random() < 0.9:
                m, b = rng.choice(loans)
            add(sp().join(["renew", d, m, b]))
        elif r < 0.90:
            debtors = sorted(x for x in lib.members if lib.members[x].owed)
            if debtors and rng.random() < 0.8:
                m = rng.choice(debtors)
                mem = lib.members[m]
            owed = mem.owed if mem else 0
            amt = rng.choice([owed, owed, max(1, owed // 2), owed + 25, rng.randint(1, 600)])
            amt = max(amt, 1)
            add(sp().join(["pay", d, m, f"{amt // 100}.{amt % 100:02d}"]))
        elif r < 0.94:
            add(sp().join(["addbook", d, b if rng.random() < 0.8 else "N" + b, "1"]))
        elif r < 0.97:
            add(sp().join(["join", d, m if rng.random() < 0.5 else m + "x"]))
        else:
            add(rng.choice(["", "  "]))
    return "".join(l + "\n" for l in lines)


cascade = """addbook 0 A 1
addbook 0 B 1
join 0 ann
join 0 bob
join 0 cat
join 0 dan
borrow 1 ann A
borrow 1 bob B
reserve 2 cat A
reserve 2 dan A
reserve 2 bob A
reserve 3 dan B
reserve 3 cat B
return 5 ann A
return 5 bob B
report 8
borrow 8 cat A
report 9
addbook 9 A 2
borrow 13 dan A
borrow 13 bob A
borrow 13 dan B
reserve 14 ann A
return 15 cat B
return 16 cat A
borrow 40 ann A
report 40
"""

fees = """addbook 0 X 3
addbook 0 Y 3
addbook 0 Z-1 1
join 0 amy 2
join 0 ben
borrow 0 amy X
borrow 0 ben X
borrow 0 ben Y
renew 14 ben Y
return 14 amy X
return 15 ben X
borrow 15 amy Y
borrow 15 amy Z-1
borrow 15 amy X
renew 28 ben Y
renew 29 ben Y
borrow 30 amy X
renew 30 amy Y
return 48 amy Y
return 50 amy Z-1
pay 50 amy 6.75
borrow 50 amy X
reserve 50 amy Z-1
pay 50 amy 0.01
borrow 50 amy X
reserve 50 amy Z-1
borrow 50 ben Z-1
return 50 ben Y
borrow 50 ben Z-1
reserve 51 amy Z-1
renew 52 ben Z-1
return 63 ben Z-1
return 64 amy X
borrow 66 amy Z-1
pay 66 ben 2.25
pay 66 ben 0.01
report 66
"""

tests = [
    "",
    "\n" + "\n".join(BAD) + "\n  \njoin 7 ann\njoin 6 bob\njoin 7 bob\njoin 007 ann\n",
    cascade,
    fees,
    script(80, ["ann", "bob", "cy"], ["B1", "B2"], 1, report_rate=0.05, step=0.5),
    script(300, ["ann", "bob", "cy", "dee", "ed"], ["B1", "B2", "C-3", "9"], 2, step=0.3),
    script(1500, [f"m{c}" for c in "abcdefghijkl"], [f"K{i}" for i in range(10)], 2, step=0.15),
    script(20000, ["".join(rng.choice("abcdefghij") for _ in range(4)) for _ in range(60)],
           [f"I-{i}" for i in range(40)], 3, report_rate=0.0005, step=0.04),
    script(20000, [f"z{c}{d}" for c in "abcdefghij" for d in "pqrst"], ["P", "Q", "R"], 2,
           report_rate=0.0005, step=0.04),
    script(3000, ["al", "bo", "ci", "du"], ["W", "X"], 3, jump_rate=0.1, report_rate=0.03, step=0.3),
]
emit(__file__, tests)
