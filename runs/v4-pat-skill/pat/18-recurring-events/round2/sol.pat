"""Calendar of single and recurring events with agenda and conflict queries."""

def is_leap(y: int) -> bool:
    """Gregorian leap year test.

    y: the year.
    returns: true for a leap year.
    """
    return (y % 4 == 0 and y % 100 != 0) or y % 400 == 0

def dim(y: int, m: int) -> int:
    """Days in a month.

    y: the year.
    m: the month 1..12.
    returns: the day count.
    """
    if m == 2:
        return 29 if is_leap(y) else 28
    if m == 4 or m == 6 or m == 9 or m == 11:
        return 30
    return 31

def to_days(y: int, m: int, d: int) -> int:
    """Days since 1900-01-01.

    y: year.
    m: month.
    d: day of month.
    returns: the day number (0 is a Monday).
    """
    var n = 365 * (y - 1900) + (y - 1) / 4 - 1899 / 4
    n = n - ((y - 1) / 100 - 1899 / 100) + ((y - 1) / 400 - 1899 / 400)
    for k in range(1, m):
        n += dim(y, k)
    return n + d - 1

def fmt_day(n: int) -> str:
    """Format a day number as YYYY-MM-DD.

    n: the day number.
    returns: the text.
    """
    var r = n
    var y = 1900
    while true:
        L = 366 if is_leap(y) else 365
        if r < L:
            break
        r -= L
        y += 1
    var m = 1
    while r >= dim(y, m):
        r -= dim(y, m)
        m += 1
    return f"{y:04d}-{m:02d}-{r + 1:02d}"

def fmt_min(t: int) -> str:
    """Format minutes since the epoch.

    t: the minute number.
    returns: `YYYY-MM-DD HH:MM`.
    """
    dd = fmt_day(t / 1440)
    r = t % 1440
    return f"{dd} {r / 60:02d}:{r % 60:02d}"

def all_digits(s: str) -> bool:
    """Tell whether s is a non-empty digit string.

    s: the text.
    returns: true if so.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def parse_date(s: str) -> Option[int]:
    """Parse a DATE.

    s: the token.
    returns: the day number, or None.
    """
    if len(s) != 10 or s[4] != '-' or s[7] != '-':
        return None
    a = s[0:4]
    b = s[5:7]
    c = s[8:10]
    if not (all_digits(a) and all_digits(b) and all_digits(c)):
        return None
    y = int(a)
    m = int(b)
    d = int(c)
    if y < 1900 or y > 2100 or m < 1 or m > 12 or d < 1 or d > dim(y, m):
        return None
    return Some(to_days(y, m, d))

def parse_time(s: str) -> int:
    """Parse a TIME.

    s: the token.
    returns: minutes after midnight, or -1.
    """
    if len(s) != 5 or s[2] != ':':
        return -1
    a = s[0:2]
    b = s[3:5]
    if not (all_digits(a) and all_digits(b)):
        return -1
    h = int(a)
    m = int(b)
    if h > 23 or m > 59:
        return -1
    return h * 60 + m

def parse_num(s: str, hi: int) -> int:
    """Parse a positive number without leading zero.

    s: the token.
    hi: the maximum.
    returns: the value or -1.
    """
    if not all_digits(s) or s[0] == '0' or len(s) > 6:
        return -1
    v = int(s)
    if v > hi:
        return -1
    return v

def parse_days(s: str) -> int:
    """Parse DAYS into a bit mask (bit 0 is MO).

    s: the token.
    returns: the mask, or -1.
    """
    codes = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
    var mask = 0
    for p in s.split(","):
        var idx = -1
        for i in range(7):
            if codes[i] == p:
                idx = i
        if idx < 0:
            return -1
        if (mask >> idx) & 1 == 1:
            return -1
        mask = mask | (1 << idx)
    return mask

def gen(d0: int, rule: str, mask: int, kind: str, lim: int) -> list[int]:
    """Generate the occurrence days of an event.

    d0: start day.
    rule: single, daily, weekly, monthly or yearly.
    mask: weekday mask for weekly.
    kind: count or until.
    lim: N or the until day.
    returns: the days in increasing order.
    """
    maxday = to_days(2100, 12, 31)
    var out: list[int] = []
    if rule == "single":
        out.append(d0)
        return out
    var y = 1900
    var m = 1
    var dd = 1
    var base = d0
    while true:
        L = 366 if is_leap(y) else 365
        if base < L:
            break
        base -= L
        y += 1
    while base >= dim(y, m):
        base -= dim(y, m)
        m += 1
    dd = base + 1
    y0 = y
    m0 = m
    var k = 0
    while true:
        var day = 0
        var ok = true
        if rule == "daily" or rule == "weekly":
            day = d0 + k
        elif rule == "monthly":
            tm = m0 - 1 + k
            yy = y0 + tm / 12
            mm = tm % 12 + 1
            if yy > 2100:
                break
            if dd > dim(yy, mm):
                ok = false
            else:
                day = to_days(yy, mm, dd)
        else:
            yy = y0 + k
            if yy > 2100:
                break
            if dd > dim(yy, m0):
                ok = false
            else:
                day = to_days(yy, m0, dd)
        k += 1
        if not ok:
            continue
        if day > maxday:
            break
        if kind == "until" and day > lim:
            break
        if rule == "weekly" and (mask >> (day % 7)) & 1 == 0:
            continue
        out.append(day)
        if kind == "count" and len(out) >= lim:
            break
    return out

class Cal:
    """The calendar.

    st: occurrence start minutes.
    en: occurrence end minutes.
    nm: occurrence names.
    cx: cancelled flags.
    first: first occurrence index per event.
    last: end index (exclusive) per event.
    """
    st: list[int]
    en: list[int]
    nm: list[str]
    cx: list[bool]
    first: dict[str, int]
    last: dict[str, int]

def collect(c: Cal, lo: int, hi: int, whole: bool) -> list[(int, str, int)]:
    """Gather live occurrences.

    c: the calendar.
    lo: low bound in minutes.
    hi: high bound in minutes (exclusive).
    whole: true for activity overlap, false for start-in-range.
    returns: sorted (start, name, end) triples.
    """
    var r: list[(int, str, int)] = []
    for i in range(len(c.st)):
        if c.cx[i]:
            continue
        s = c.st[i]
        e = c.en[i]
        if whole:
            if s < hi and e > lo:
                r.append((s, c.nm[i], e))
        else:
            if s >= lo and s < hi:
                r.append((s, c.nm[i], e))
    return sorted(r)

def valid_name(name: str) -> bool:
    """Tell whether a token is a valid NAME.

    name: the token.
    returns: true if valid.
    """
    if len(name) == 0:
        return false
    for ch in name:
        isw = (ch >= 'a' and ch <= 'z') or (ch >= 'A' and ch <= 'Z') or (ch >= '0' and ch <= '9') or ch == '_'
        if not isw:
            return false
    return true

def bad(n: int, msg: str):
    """Report a rejected command.

    n: line number.
    msg: message.
    """
    print(f"line {n}: {msg}")

def run(c: var Cal, n: int, t: list[str]) -> bool:
    """Execute one command.

    c: the calendar.
    n: line number.
    t: tokens.
    returns: true if rejected.
    """
    cmd = t[0]
    k = len(t)
    if cmd == "cancel" or cmd == "agenda":
        if k != 3:
            bad(n, "bad command")
            return true
    elif cmd == "conflicts":
        if k != 2:
            bad(n, "bad command")
            return true
    elif cmd == "event":
        var okshape = false
        if k == 5:
            okshape = true
        elif k == 8:
            okshape = t[5] == "daily" or t[5] == "monthly" or t[5] == "yearly"
        elif k == 9:
            okshape = t[5] == "weekly"
        if okshape and k > 5 and t[k - 2] != "count" and t[k - 2] != "until":
            okshape = false
        if not okshape:
            bad(n, "bad command")
            return true
    else:
        bad(n, "bad command")
        return true
    if cmd == "event":
        name = t[1]
        if not valid_name(name):
            bad(n, f"bad name {name}")
            return true
        d0 = parse_date(t[2]).unwrap_or(-1)
        if d0 < 0:
            bad(n, f"bad date {t[2]}")
            return true
        tm = parse_time(t[3])
        if tm < 0:
            bad(n, f"bad time {t[3]}")
            return true
        dur = parse_num(t[4], 10080)
        if dur < 0:
            bad(n, f"bad duration {t[4]}")
            return true
        var rule = "single"
        var mask = 0
        var kind = "count"
        var lim = 0
        if k > 5:
            rule = t[5]
            if rule == "weekly":
                mask = parse_days(t[6])
                if mask < 0:
                    bad(n, f"bad days {t[6]}")
                    return true
            kind = t[k - 2]
            lt = t[k - 1]
            if kind == "count":
                lim = parse_num(lt, 9999)
                if lim < 0:
                    bad(n, f"bad count {lt}")
                    return true
            else:
                lim = parse_date(lt).unwrap_or(-1)
                if lim < 0:
                    bad(n, f"bad date {lt}")
                    return true
        if name in c.first:
            bad(n, f"duplicate event {name}")
            return true
        if kind == "until" and k > 5 and lim < d0:
            bad(n, "until before start")
            return true
        days = gen(d0, rule, mask, kind, lim)
        c.first[name] = len(c.st)
        for d in days:
            c.st.append(d * 1440 + tm)
            c.en.append(d * 1440 + tm + dur)
            c.nm.append(name)
            c.cx.append(false)
        c.last[name] = len(c.st)
        return false
    if cmd == "cancel":
        name = t[1]
        if not valid_name(name):
            bad(n, f"bad name {name}")
            return true
        d = parse_date(t[2])
        match d:
            case None:
                bad(n, f"bad date {t[2]}")
                return true
            case Some(dv):
                match c.first.get(name):
                    case None:
                        bad(n, f"unknown event {name}")
                        return true
                    case Some(a):
                        b = c.last[name]
                        for i in range(a, b):
                            if c.st[i] / 1440 == dv:
                                if c.cx[i]:
                                    break
                                c.cx[i] = true
                                return false
                        bad(n, f"no occurrence {name} {t[2]}")
                        return true
        return false
    if cmd == "agenda":
        f = parse_date(t[1]).unwrap_or(-1)
        if f < 0:
            bad(n, f"bad date {t[1]}")
            return true
        g = parse_date(t[2]).unwrap_or(-1)
        if g < 0:
            bad(n, f"bad date {t[2]}")
            return true
        if f > g:
            bad(n, "bad range")
            return true
        r = collect(c, f * 1440, (g + 1) * 1440, false)
        var out = f"agenda {t[1]} {t[2]}: {len(r)}"
        for x in r:
            out += f"\n{fmt_min(x[0])} {fmt_min(x[2])} {x[1]}"
        print(out)
        return false
    d = parse_date(t[1]).unwrap_or(-1)
    if d < 0:
        bad(n, f"bad date {t[1]}")
        return true
    r = collect(c, d * 1440, (d + 1) * 1440, true)
    var lines: list[str] = []
    for i in range(len(r)):
        for j in range(i + 1, len(r)):
            if r[j][0] >= r[i][2]:
                break
            if r[i][0] < r[j][2]:
                lines.append(f"{fmt_min(r[i][0])} {r[i][1]} overlaps {fmt_min(r[j][0])} {r[j][1]}")
    var out = f"conflicts {t[1]}: {len(lines)}"
    for l in lines:
        out += "\n" + l
    print(out)
    return false

def main() throws IoError:
    """Read commands from stdin and execute them.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var c = Cal(st = [], en = [], nm = [], cx = [], first = {}, last = {})
    var rejected = false
    for i, line in enumerate(lines, 1):
        toks = [w for w in line.split(" ") if w != ""]
        if len(toks) == 0:
            continue
        if run(c, i, toks):
            rejected = true
    if rejected:
        exit(1)
