```pat
"""Calendar of single and recurring events with agenda and conflict queries."""

def is_digit(c: char) -> bool:
    """Tell whether a char is a decimal digit.

    c: the char.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def leap(y: int) -> bool:
    """Gregorian leap year test.

    y: the year.
    returns: true when leap.
    """
    return (y % 4 == 0 and y % 100 != 0) or y % 400 == 0

def dim(y: int, m: int) -> int:
    """Days in a month.

    y: the year.
    m: the month, 1 to 12.
    returns: the day count.
    """
    if m == 2:
        if leap(y):
            return 29
        return 28
    if m == 4 or m == 6 or m == 9 or m == 11:
        return 30
    return 31

def leaps_upto(n: int) -> int:
    """Count leap years from year 1 to n.

    n: the last year.
    returns: the count.
    """
    return n / 4 - n / 100 + n / 400

def daynum(y: int, m: int, d: int) -> int:
    """Days since 1900-01-01.

    y: the year.
    m: the month.
    d: the day of the month.
    returns: the day number.
    """
    var s = 365 * (y - 1900) + leaps_upto(y - 1) - leaps_upto(1899)
    for mm in range(1, m):
        s += dim(y, mm)
    return s + d - 1

def parse_date(s: str) -> int:
    """Parse a DATE.

    s: the token.
    returns: the day number or -1 when invalid.
    """
    if len(s) != 10:
        return -1
    for i in range(10):
        c = s[i]
        if i == 4 or i == 7:
            if c != '-':
                return -1
        else:
            if not is_digit(c):
                return -1
    y = s[0:4].parse_int().unwrap_or(0)
    m = s[5:7].parse_int().unwrap_or(0)
    d = s[8:10].parse_int().unwrap_or(0)
    if y < 1900 or y > 2100:
        return -1
    if m < 1 or m > 12:
        return -1
    if d < 1 or d > dim(y, m):
        return -1
    return daynum(y, m, d)

def parse_time(s: str) -> int:
    """Parse a TIME.

    s: the token.
    returns: minutes since midnight or -1.
    """
    if len(s) != 5:
        return -1
    if s[2] != ':':
        return -1
    for i in range(5):
        if i != 2 and not is_digit(s[i]):
            return -1
    h = s[0:2].parse_int().unwrap_or(99)
    mi = s[3:5].parse_int().unwrap_or(99)
    if h > 23 or mi > 59:
        return -1
    return h * 60 + mi

def parse_num(s: str, maxv: int) -> int:
    """Parse a positive number without leading zero.

    s: the token.
    maxv: the largest allowed value.
    returns: the value or -1.
    """
    if len(s) == 0 or len(s) > 5:
        return -1
    for c in s:
        if not is_digit(c):
            return -1
    if s[0] == '0':
        return -1
    v = s.parse_int().unwrap_or(-1)
    if v < 1 or v > maxv:
        return -1
    return v

def valid_name(s: str) -> bool:
    """Check a NAME.

    s: the token.
    returns: true when valid.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = is_digit(c) or (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'
        if not ok:
            return false
    return true

def parse_days(s: str) -> int:
    """Parse DAYS into a weekday bit mask.

    s: the token.
    returns: the mask (bit 0 is MO) or -1.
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

def gen(kind: int, y: int, m: int, d: int, start: int, mask: int, limit: int, cnt: int) -> list[int]:
    """Generate the occurrence days of an event.

    kind: 0 single, 1 daily, 2 weekly, 3 monthly, 4 yearly.
    y: start year.
    m: start month.
    d: start day of month.
    start: start day number.
    mask: weekday mask.
    limit: last allowed day number.
    cnt: maximum number of occurrences.
    returns: increasing day numbers.
    """
    var out: list[int] = []
    if kind == 0:
        out.append(start)
        return out
    if kind == 1 or kind == 2:
        var day = start
        while day <= limit and len(out) < cnt:
            if kind == 1 or (mask >> (day % 7)) & 1 == 1:
                out.append(day)
            day += 1
        return out
    var yy = y
    var mm = m
    while yy <= 2100 and len(out) < cnt:
        if d <= dim(yy, mm):
            dn = daynum(yy, mm, d)
            if dn > limit:
                break
            out.append(dn)
        if kind == 3:
            mm += 1
            if mm > 12:
                mm = 1
                yy += 1
        else:
            yy += 1
    return out

def fmt(a: int) -> str:
    """Format an absolute minute as date and time.

    a: minutes since 1900-01-01 00:00.
    returns: YYYY-MM-DD HH:MM.
    """
    day = a / 1440
    tm = a % 1440
    var y = 1900 + day * 400 / 146097
    while daynum(y, 1, 1) > day:
        y -= 1
    while daynum(y + 1, 1, 1) <= day:
        y += 1
    var rem = day - daynum(y, 1, 1)
    var m = 1
    while rem >= dim(y, m):
        rem -= dim(y, m)
        m += 1
    dd = rem + 1
    h = tm / 60
    mi = tm % 60
    return f"{y:04d}-{m:02d}-{dd:02d} {h:02d}:{mi:02d}"

def has_day(xs: list[int], d: int) -> bool:
    """Binary search in a sorted list.

    xs: sorted days.
    d: the wanted day.
    returns: true when present.
    """
    var lo = 0
    var hi = len(xs) - 1
    while lo <= hi:
        mid = (lo + hi) / 2
        if xs[mid] == d:
            return true
        if xs[mid] < d:
            lo = mid + 1
        else:
            hi = mid - 1
    return false

def shape_ok(t: list[str]) -> bool:
    """Check the shape of a command.

    t: its tokens.
    returns: true when well shaped.
    """
    n = len(t)
    c = t[0]
    if c == "cancel" or c == "agenda":
        return n == 3
    if c == "conflicts":
        return n == 2
    if c != "event":
        return false
    if n == 5:
        return true
    if n == 8 or n == 9:
        k = t[5]
        if n == 8 and not (k == "daily" or k == "monthly" or k == "yearly"):
            return false
        if n == 9 and k != "weekly":
            return false
        return t[n - 2] == "count" or t[n - 2] == "until"
    return false

def main() throws IoError:
    """Read commands from stdin and answer them."""
    lines = open("/dev/stdin", "r")?.lines()?
    var names: dict[str, int] = {}
    var e_name: list[str] = []
    var e_time: list[int] = []
    var e_dur: list[int] = []
    var e_days: list[list[int]] = []
    var e_canc: list[set[int]] = []
    var failed = false
    for ln, line in enumerate(lines, 1):
        t = [w for w in line.split(" ") if w != ""]
        n = len(t)
        if n == 0:
            continue
        if not shape_ok(t):
            print(f"line {ln}: bad command")
            failed = true
            continue
        c = t[0]
        if c == "event":
            var err = ""
            if not valid_name(t[1]):
                err = "bad name " + t[1]
            elif parse_date(t[2]) < 0:
                err = "bad date " + t[2]
            elif parse_time(t[3]) < 0:
                err = "bad time " + t[3]
            elif parse_num(t[4], 10080) < 0:
                err = "bad duration " + t[4]
            var mask = 0
            if err == "" and n == 9:
                mask = parse_days(t[6])
                if mask < 0:
                    err = "bad days " + t[6]
            var until = -1
            var cnt = 1000000000
            if err == "" and n >= 8:
                if t[n - 2] == "count":
                    cnt = parse_num(t[n - 1], 9999)
                    if cnt < 0:
                        err = "bad count " + t[n - 1]
                else:
                    until = parse_date(t[n - 1])
                    if until < 0:
                        err = "bad date " + t[n - 1]
            if err == "":
                if t[1] in names:
                    err = "duplicate event " + t[1]
            start = parse_date(t[2])
            if err == "" and until >= 0 and until < start:
                err = "until before start"
            if err != "":
                print(f"line {ln}: {err}")
                failed = true
                continue
            var kind = 0
            if n > 5:
                if t[5] == "daily":
                    kind = 1
                elif t[5] == "weekly":
                    kind = 2
                elif t[5] == "monthly":
                    kind = 3
                else:
                    kind = 4
            maxday = daynum(2100, 12, 31)
            var limit = maxday
            if until >= 0 and until < limit:
                limit = until
            y = t[2][0:4].parse_int().unwrap_or(0)
            m = t[2][5:7].parse_int().unwrap_or(0)
            d = t[2][8:10].parse_int().unwrap_or(0)
            var occ = gen(kind, y, m, d, start, mask, limit, cnt)
            names.set(t[1], len(e_name))
            e_name.append(t[1])
            e_time.append(parse_time(t[3]))
            e_dur.append(parse_num(t[4], 10080))
            e_days.append(move occ)
            var cs: set[int] = set()
            e_canc.append(move cs)
        elif c == "cancel":
            if not valid_name(t[1]):
                print(f"line {ln}: bad name {t[1]}")
                failed = true
                continue
            d = parse_date(t[2])
            if d < 0:
                print(f"line {ln}: bad date {t[2]}")
                failed = true
                continue
            match names.get(t[1]):
                case None:
                    print(f"line {ln}: unknown event {t[1]}")
                    failed = true
                case Some(idx):
                    if has_day(e_days[idx], d) and not (d in e_canc[idx]):
                        e_canc[idx].add(d)
                    else:
                        print(f"line {ln}: no occurrence {t[1]} {t[2]}")
                        failed = true
        elif c == "agenda":
            f = parse_date(t[1])
            if f < 0:
                print(f"line {ln}: bad date {t[1]}")
                failed = true
                continue
            tt = parse_date(t[2])
            if tt < 0:
                print(f"line {ln}: bad date {t[2]}")
                failed = true
                continue
            if f > tt:
                print(f"line {ln}: bad range")
                failed = true
                continue
            var res: list[(int, str, int)] = []
            for idx in range(len(e_name)):
                for d in e_days[idx]:
                    if d >= f and d <= tt and not (d in e_canc[idx]):
                        s0 = d * 1440 + e_time[idx]
                        res.append((s0, e_name[idx], s0 + e_dur[idx]))
            sr = sorted(res)
            print(f"agenda {t[1]} {t[2]}: {len(sr)}")
            for r in sr:
                print(f"{fmt(r[0])} {fmt(r[2])} {r[1]}")
        else:
            dd = parse_date(t[1])
            if dd < 0:
                print(f"line {ln}: bad date {t[1]}")
                failed = true
                continue
            var act: list[(int, str, int)] = []
            lo = dd * 1440
            hi = (dd + 1) * 1440
            for idx in range(len(e_name)):
                for d in e_days[idx]:
                    s0 = d * 1440 + e_time[idx]
                    en = s0 + e_dur[idx]
                    if s0 < hi and en > lo and not (d in e_canc[idx]):
                        act.append((s0, e_name[idx], en))
            sa = sorted(act)
            var out: list[str] = []
            for i in range(len(sa)):
                for j in range(i + 1, len(sa)):
                    if sa[j][0] >= sa[i][2]:
                        break
                    out.append(f"{fmt(sa[i][0])} {sa[i][1]} overlaps {fmt(sa[j][0])} {sa[j][1]}")
            print(f"conflicts {t[1]}: {len(out)}")
            for o in out:
                print(o)
    if failed:
        exit(1)
```