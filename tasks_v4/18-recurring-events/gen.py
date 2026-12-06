import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit
import datetime

rng = random.Random(1818)
WD = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
LIMIT = 200000


def occurrences(toks):
    """Number of occurrences an event command defines (for the statement's bound), or 0 if invalid."""
    if len(toks) not in (5, 8, 9):
        return 0
    try:
        y, m, d = (int(x) for x in toks[2].split("-"))
        start = datetime.date(y, m, d)
    except (ValueError, IndexError):
        return 0
    if len(toks) == 5:
        return 1
    rule, kind, val = toks[5], toks[-2], toks[-1]
    count = int(val) if kind == "count" and val.isdigit() else None
    until = datetime.date(2100, 12, 31)
    if kind == "until":
        try:
            until = min(until, datetime.date(*(int(x) for x in val.split("-"))))
        except ValueError:
            return 0
    if rule == "weekly":
        days = {WD.index(x) for x in toks[6].split(",") if x in WD}
        n, cur = 0, start
        while cur <= until and (count is None or n < count):
            n += cur.weekday() in days
            cur += datetime.timedelta(1)
        return n
    if rule == "daily":
        n = (until - start).days + 1
        return max(0, min(n, count) if count else n)
    return count or 2412


def fmt_date(d):
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d}"


def rand_date(lo=1900, hi=2100, edge=0.3):
    if rng.random() < edge:
        y = rng.choice([1900, 2000, 2100, 2023, 2024, rng.randint(lo, hi)])
        y = min(max(y, lo), hi)
        m = rng.choice([1, 2, 2, 12, rng.randint(1, 12)])
        d = rng.choice([28, 29, 30, 31, 1])
        while True:
            try:
                return datetime.date(y, m, d)
            except ValueError:
                d -= 1
    return datetime.date(rng.randint(lo, hi), rng.randint(1, 12), rng.randint(1, 28))


def rand_time():
    return f"{rng.choice([0, 23, rng.randint(0, 23)]):02d}:{rng.choice([0, 30, 59, rng.randint(0, 59)]):02d}"


def rand_days():
    return ",".join(rng.sample(WD, rng.randint(1, 7)))


BAD_DATES = ["2023-02-29", "1900-02-29", "2100-02-29", "2000-02-30", "2101-01-01", "1899-12-31", "2024-13-01",
             "2024-00-10", "2024-04-31", "2024-1-01", "24-01-01", "2024/01/01", "2024-01-1", "x"]
BAD_TIMES = ["24:00", "12:60", "9:00", "12-00", "1200", "12:5", "-1:00"]
BAD_DURS = ["0", "010", "10081", "-5", "1.5", "99999999999999999999"]
BAD_DAYS = ["MO,,WE", "mo", "MO,MO", "MON", ",", "MO,", "SU;SA"]
BAD_COUNTS = ["0", "01", "10000", "-1", "x"]
BAD_NAMES = ["bad-name", "a.b", "x+y"]


class Gen:
    def __init__(self, span=(1900, 2100)):
        self.names = []
        self.span = span
        self.total = 0

    def event(self, err=0.0, maxcount=60, years=3, single=0.25, name=None):
        if name is None:
            name = rng.choice(["standup", "review", "gym", "rent", "bday", "night", "lunch", "Sync_2", "a", "B",
                               "oncall", "trip", "x1", "z"]) + rng.choice(["", "", str(rng.randint(0, 99))])
            if name in self.names and rng.random() < 0.85:
                name += f"_{len(self.names)}"
        start = rand_date(*self.span)
        dur = rng.choice([1, 15, 30, 60, 90, 120, 600, 1440, 2000, 10080, rng.randint(1, 300)])
        toks = ["event", name, fmt_date(start), rand_time(), str(dur)]
        if rng.random() > single:
            rule = rng.choice(["daily", "weekly", "weekly", "monthly", "yearly"])
            toks.append(rule)
            if rule == "weekly":
                toks.append(rand_days())
            if rng.random() < 0.5:
                toks += ["count", str(rng.randint(1, maxcount))]
            else:
                hi = min(start.year + (years if rule in ("daily", "weekly") else 4 * years), 2100)
                until = rand_date(start.year, hi, 0.4)
                if until < start and rng.random() < 0.9:
                    until = start
                toks += ["until", fmt_date(until)]
        if rng.random() < err:
            toks = self.corrupt(toks)
        self.total += occurrences(toks)
        assert self.total <= LIMIT
        self.names.append(name)
        return " ".join(toks)

    def corrupt(self, toks):
        r = rng.randrange(9)
        if r == 0:
            toks[2] = rng.choice(BAD_DATES)
        elif r == 1:
            toks[3] = rng.choice(BAD_TIMES)
        elif r == 2:
            toks[4] = rng.choice(BAD_DURS)
        elif r == 3 and len(toks) == 9:
            toks[6] = rng.choice(BAD_DAYS)
        elif r == 4 and len(toks) > 5:
            if toks[-2] == "count":
                toks[-1] = rng.choice(BAD_COUNTS)
            else:
                toks[-1] = rng.choice(BAD_DATES)
        elif r == 5:
            toks[1] = rng.choice(BAD_NAMES)
        elif r == 6:
            toks = rng.choice([toks[:6], toks[:5] + ["hourly", "count", "3"], toks[:5] + ["weekly", "count", "3"],
                               toks[:5] + ["daily", "MO", "count", "3"], toks[:5] + ["daily", "times", "3"],
                               toks + ["extra"], toks[:4]])
        elif r == 7 and len(toks) > 5:
            toks[-2:] = ["until", "1900-01-01"]
        elif self.names:
            toks[1] = rng.choice(self.names)
        return toks

    def query(self, err=0.0, width=40):
        r = rng.random()
        if r < 0.35 and self.names:
            name = rng.choice(self.names + ["nobody"] * (err > 0))
            d = rand_date(*self.span)
            return f"cancel {name} {fmt_date(d)}"
        if r < 0.7:
            a = rand_date(*self.span)
            b = a + datetime.timedelta(rng.randint(-2 if err else 0, width))
            b = min(b, datetime.date(2100, 12, 31))
            if err and rng.random() < 0.2:
                return f"agenda {fmt_date(a)} {rng.choice(BAD_DATES)}"
            return f"agenda {fmt_date(a)} {fmt_date(b)}"
        if err and rng.random() < 0.1:
            return rng.choice(["conflicts", "conflicts 2024-02-30", "agenda 2024-01-01", "list", "cancel x",
                               "Event a 2024-01-01 10:00 5"])
        return f"conflicts {fmt_date(rand_date(*self.span))}"


def targeted_cancels(lines, k):
    """Cancel lines aimed at real occurrences: reuse the start date of single events and of the first occurrences."""
    out = []
    for l in lines:
        t = l.split()
        if t[0] == "event" and len(t) >= 5 and rng.random() < k:
            out.append(f"cancel {t[1]} {t[2]}")
    return out


def session(n_events, n_queries, err, span, maxcount=60, years=3, width=40):
    g = Gen(span)
    lines = [g.event(err, maxcount, years) for _ in range(n_events)]
    tail = [g.query(err, width) for _ in range(n_queries)] + targeted_cancels(lines, 0.5)
    rng.shuffle(tail)
    mixed = []
    for l in lines + tail:
        if rng.random() < 0.15 and mixed:
            mixed.insert(rng.randrange(len(mixed)), l)
        else:
            mixed.append(l)
    # Queries must mostly come after the events they see: keep the events first, sprinkle a few.
    return mixed


def text(lines):
    return "".join(l + "\n" for l in lines)


hand_dates = [
    "event leap 2000-02-29 12:00 60 yearly until 2100-12-31",
    "event cent 1900-02-28 23:59 2 daily count 3",
    "event eom 2023-01-31 10:00 30 monthly count 7",
    "event d30 2024-01-30 10:00 30 monthly until 2024-12-31",
    "event wk 2024-12-30 22:00 180 weekly SU,MO count 5",
    "event last 2100-12-31 23:00 120 daily count 5",
    "event first 1900-01-01 00:00 10080",
    "agenda 1900-01-01 1900-03-02",
    "agenda 2096-01-01 2100-12-31",
    "agenda 2023-01-01 2024-12-31",
    "agenda 2025-01-01 2025-01-31",
    "conflicts 1900-01-07",
    "conflicts 1900-01-08",
    "conflicts 2100-12-31",
    "cancel leap 2004-02-29",
    "cancel leap 2004-02-29",
    "cancel leap 2005-02-28",
    "cancel eom 2023-02-28",
    "cancel eom 2023-03-31",
    "agenda 2003-01-01 2008-12-31",
    "agenda 2023-01-01 2023-06-30",
]
hand_errors = [
    "event a 2023-02-29 10:00 30",
    "event a 2024-02-29 24:00 30",
    "event a 2024-02-29 10:00 0",
    "event a 2024-02-29 10:00 010",
    "event a 2024-02-29 10:00 10081",
    "event a 2024-02-29 10:00 10080 weekly MO,MO count 2",
    "event a 2024-02-29 10:00 30 weekly mo count 2",
    "event a 2024-02-29 10:00 30 daily count 0",
    "event a 2024-02-29 10:00 30 daily count 10000",
    "event a 2024-02-29 10:00 30 daily until 2024-02-28",
    "event a 2024-02-29 10:00 30 daily until 2024-02-30",
    "event a 2024-02-29 10:00 30 daily",
    "event a 2024-02-29 10:00 30 count 3",
    "event a 2024-02-29 10:00 30 weekly count 3",
    "event a 2024-02-29 10:00 30 daily MO count 3",
    "event a 2024-02-29 10:00 30 hourly count 3",
    "event a-b 2023-02-29 24:00 0",
    "event a 2023-02-29 24:00 0",
    "event a 2024-02-29 24:00 0",
    "event a 2024-02-29 10:00 30 daily until 2024-02-29",
    "event a 1999-01-01 10:00 30",
    "cancel b 2024-02-29",
    "cancel a 2023-02-29",
    "cancel a 2024-03-01",
    "cancel a-b 2024-03-01",
    "cancel a 2024-02-29",
    "cancel a 2024-02-29",
    "agenda 2024-03-01 2024-02-29",
    "agenda 2024-02-29 2024-02-29",
    "agenda 2024-02-29 2024-02-30",
    "conflicts 2024-02-29 2024-03-01",
    "cancel a",
    "list",
    "",
    "   agenda    1999-01-01   1999-01-01   ",
    "event b 1901-01-01 00:00 1 weekly SU,SA,FR,TH,WE,TU,MO count 9999",
    "agenda 1901-01-01 1901-01-02",
]
dense = Gen((2030, 2030))
dense_lines = [dense.event(0.0, 30, 1, 0.5) for _ in range(40)]
dense_lines += [f"conflicts 2030-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}" for _ in range(30)]
dense_lines += [f"agenda 2030-{m:02d}-01 2030-{m:02d}-10" for m in range(1, 13)]

big = session(150, 400, 0.05, (1990, 2040), maxcount=2000, years=8, width=60)

tests = [
    "",
    text(hand_dates),
    text(hand_errors),
    text(session(10, 25, 0.0, (2023, 2025))),
    text(session(25, 60, 0.25, (2020, 2030))),
    text(dense_lines),
    text(session(40, 100, 0.15, (1900, 2100), years=50, width=400)),
    text(big),
    text(session(60, 300, 0.2, (2024, 2026), maxcount=200, width=10)),
    text(session(5, 5, 0.0, (2099, 2100), maxcount=9999, years=2, width=800)
         + ["event daily1900 1900-01-01 06:00 30 daily until 2100-12-31", "agenda 1999-12-30 2000-01-02",
            "cancel daily1900 2000-02-29", "conflicts 2000-02-29", "agenda 2100-12-30 2100-12-31"]),
]
emit(__file__, tests)
