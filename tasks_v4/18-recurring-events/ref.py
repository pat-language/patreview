"""Calendar of recurring events.

Dates are handled as day numbers computed by hand (no datetime module), as in a language
whose standard library has no calendar.
"""
import bisect
import re
import sys

NAME = re.compile(r"[A-Za-z0-9_]+")
DATE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
TIME = re.compile(r"([0-9]{2}):([0-9]{2})")
POSITIVE = re.compile(r"[1-9][0-9]*")
WEEKDAYS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
FIRST_YEAR, LAST_YEAR = 1900, 2100
DAY = 1440


class Reject(Exception):
    pass


def leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def month_days(y, m):
    return [31, 29 if leap(y) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]


YEAR_START = {}  # day number of January 1st; day 0 is 1900-01-01
_n = 0
for _y in range(FIRST_YEAR, LAST_YEAR + 3):
    YEAR_START[_y] = _n
    _n += 366 if leap(_y) else 365
LAST_DAY = YEAR_START[LAST_YEAR + 1] - 1


def day_number(y, m, d):
    return YEAR_START[y] + sum(month_days(y, mm) for mm in range(1, m)) + d - 1


def civil(n):
    """(y, m, d) of day number n."""
    y = FIRST_YEAR
    while YEAR_START[y + 1] <= n:
        y += 1
    n -= YEAR_START[y]
    m = 1
    while n >= month_days(y, m):
        n -= month_days(y, m)
        m += 1
    return y, m, n + 1


def weekday(n):
    """0 = Monday; 1900-01-01 was a Monday."""
    return n % 7


def fmt_minute(t):
    y, m, d = civil(t // DAY)
    return f"{y:04d}-{m:02d}-{d:02d} {t % DAY // 60:02d}:{t % 60:02d}"


def parse_date(tok):
    m = DATE.fullmatch(tok)
    if m:
        y, mo, d = (int(g) for g in m.groups())
        if FIRST_YEAR <= y <= LAST_YEAR and 1 <= mo <= 12 and 1 <= d <= month_days(y, mo):
            return day_number(y, mo, d)
    raise Reject(f"bad date {tok}")


def parse_time(tok):
    m = TIME.fullmatch(tok)
    if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
        raise Reject(f"bad time {tok}")
    return int(m.group(1)) * 60 + int(m.group(2))


def parse_positive(tok, limit, what):
    if not POSITIVE.fullmatch(tok) or int(tok) > limit:
        raise Reject(f"bad {what} {tok}")
    return int(tok)


def parse_name(tok):
    if not NAME.fullmatch(tok):
        raise Reject(f"bad name {tok}")
    return tok


def parse_days(tok):
    items = tok.split(",")
    if any(i not in WEEKDAYS for i in items) or len(set(items)) != len(items):
        raise Reject(f"bad days {tok}")
    return {WEEKDAYS.index(i) for i in items}


def candidates(rule, start, days):
    """Candidate occurrence days of a rule, in increasing order, up to the last supported day."""
    if rule is None:
        yield start
        return
    if rule in ("daily", "weekly"):
        for n in range(start, LAST_DAY + 1):
            if rule == "daily" or weekday(n) in days:
                yield n
        return
    y, m, d = civil(start)
    while y <= LAST_YEAR:
        if d <= month_days(y, m):
            yield day_number(y, m, d)
        if rule == "yearly":
            y += 1
        else:
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)


class Event:
    def __init__(self, name, start, minute, duration, rule, days, count, until):
        self.name, self.minute, self.duration = name, minute, duration
        self.days = []
        for n in candidates(rule, start, days):
            if (count is not None and len(self.days) == count) or (until is not None and n > until):
                break
            self.days.append(n)
        self.cancelled = set()

    def between(self, lo, hi):
        """(start minute, end minute, name) of each live occurrence starting on a day in [lo, hi]."""
        i = bisect.bisect_left(self.days, lo)
        out = []
        while i < len(self.days) and self.days[i] <= hi:
            if self.days[i] not in self.cancelled:
                s = self.days[i] * DAY + self.minute
                out.append((s, s + self.duration, self.name))
            i += 1
        return out


def start_name(occ):
    return occ[0], occ[2]


def define(toks, events):
    if len(toks) not in (5, 8, 9):
        raise Reject("bad command")
    rule = toks[5] if len(toks) > 5 else None
    limit = toks[-2] if len(toks) > 5 else None
    if rule is not None:
        if (len(toks) == 9) != (rule == "weekly") or rule not in ("daily", "weekly", "monthly", "yearly"):
            raise Reject("bad command")
        if limit not in ("count", "until"):
            raise Reject("bad command")
    name = parse_name(toks[1])
    start = parse_date(toks[2])
    minute = parse_time(toks[3])
    duration = parse_positive(toks[4], 10080, "duration")
    days = parse_days(toks[6]) if rule == "weekly" else None
    count = parse_positive(toks[-1], 9999, "count") if limit == "count" else None
    until = parse_date(toks[-1]) if limit == "until" else None
    if name in events:
        raise Reject(f"duplicate event {name}")
    if until is not None and until < start:
        raise Reject("until before start")
    events[name] = Event(name, start, minute, duration, rule, days, count, until)


def run(toks, events, out):
    cmd = toks[0]
    if cmd == "event":
        define(toks, events)
    elif cmd == "cancel" and len(toks) == 3:
        name = parse_name(toks[1])
        day = parse_date(toks[2])
        if name not in events:
            raise Reject(f"unknown event {name}")
        ev = events[name]
        i = bisect.bisect_left(ev.days, day)
        if i == len(ev.days) or ev.days[i] != day or day in ev.cancelled:
            raise Reject(f"no occurrence {name} {toks[2]}")
        ev.cancelled.add(day)
    elif cmd == "agenda" and len(toks) == 3:
        lo, hi = parse_date(toks[1]), parse_date(toks[2])
        if lo > hi:
            raise Reject("bad range")
        occ = sorted((o for ev in events.values() for o in ev.between(lo, hi)), key=start_name)
        out.append(f"agenda {toks[1]} {toks[2]}: {len(occ)}")
        out += [f"{fmt_minute(s)} {fmt_minute(e)} {name}" for s, e, name in occ]
    elif cmd == "conflicts" and len(toks) == 2:
        day = parse_date(toks[1])
        lo, hi = day * DAY, (day + 1) * DAY
        occ = [o for ev in events.values() for o in ev.between(day - 7, day) if o[0] < hi and o[1] > lo]
        occ.sort(key=start_name)
        pairs = [(a, b) for i, a in enumerate(occ) for b in occ[i + 1:] if b[0] < a[1]]
        out.append(f"conflicts {toks[1]}: {len(pairs)}")
        out += [f"{fmt_minute(a[0])} {a[2]} overlaps {fmt_minute(b[0])} {b[2]}" for a, b in pairs]
    else:
        raise Reject("bad command")


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    events, out = {}, []
    failed = False
    for no, line in enumerate(lines, 1):
        toks = [t for t in line.split(" ") if t]
        if not toks:
            continue
        try:
            run(toks, events, out)
        except Reject as e:
            out.append(f"line {no}: {e}")
            failed = True
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(1 if failed else 0)


main()
