```pat
"""Calendar of single and recurring events with cancellations, agenda and conflict queries."""

def dim(y: int, m: int) -> int:
    """Days in a month.

    y: the year.
    m: the month, 1 to 12.
    returns: the number of days.
    """
    if m == 2:
        if (y % 4 == 0 and y % 100 != 0) or y % 400 == 0:
            return 29
        return 28
    if m == 4 or m == 6 or m == 9 or m == 11:
        return 30
    return 31

def leaps(n: int) -> int:
    """Leap years up to a year.

    n: the year.
    returns: the count of leap years from year 1 to n.
    """
    return n / 4 - n / 100 + n / 400

def daynum(y: int, m: int, d: int) -> int:
    """Days since 1900-01-01.

    y: the year.
    m: the month.
    d: the day.
    returns: the day number, 0 for 1900-01-01.
    """
    var n = (y - 1900) * 365 + leaps(y - 1) - 460
    for mm in range(1, m):
        n += dim(y, mm)
    return n + d - 1

def isdig(c: char) -> bool:
    """Whether a char is a digit.

    c: the char.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def val(s: str, a: int, b: int) -> int:
    """Value of the digits s[a..b).

    s: the text, digits there.
    a: first index.
    b: end index.
    returns: the number.
    """
    var n = 0
    for i in range(a, b):
        n = n * 10 + int(s[i]) - 48
    return n

def date_of(s: str) -> int:
    """Parse a date.

    s: the token.
    returns: the day number, or -1 when invalid.
    """
    if len(s) != 10:
        return -1
    if s[4] != '-' or s[7] != '-':
        return -1
    for i in range(10):
        if i != 4 and i != 7 and not isdig(s[i]):
            return -1
    y = val(s, 0, 4)
    m = val(s, 5, 7)
    d = val(s, 8, 10)
    if y < 1900 or y > 2100 or m < 1 or m > 12:
        return -1
    if d < 1 or d > dim(y, m):
        return -1
    return daynum(y, m, d)

def time_of(s: str) -> int:
    """Parse a time.

    s: the token.
    returns: minutes since midnight, or -1.
    """
    if len(s) != 5 or s[2] != ':':
        return -1
    for i in [0, 1, 3, 4]:
        if not isdig(s[i]):
            return -1
    h = val(s, 0, 2)
    m = val(s, 3, 5)
    if h > 23 or m > 59:
        return -1
    return h * 60 + m

def num_of(s: str, hi: int) -> int:
    """Parse a number without leading zero.

    s: the token.
    hi: the maximum allowed.
    returns: the value, or -1.
    """
    if len(s) == 0 or len(s) > 5 or s[0] == '0':
        return -1
    for c in s:
        if not isdig(c):
            return -1
    n = val(s, 0, len(s))
    if n < 1 or n > hi:
        return -1
    return n

def days_of(s: str) -> int:
    """Parse a weekday list.

    s: the token.
    returns: a bit mask (MO is bit 0), or -1.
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
        if ((mask >> idx) & 1) == 1:
            return -1
        mask = mask | (1 << idx)
    return mask

def name_ok(s: str) -> bool:
    """Whether a token is a valid name.

    s: the token.
    returns: true when valid.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or isdig(c) or c == '_'
        if not ok:
            return false
    return true

def shape_ok(t: list[str]) -> bool:
    """Check the shape of a command.

    t: the tokens.
    returns: true when well formed.
    """
    n = len(t)
    if t[0] == "cancel" or t[0] == "agenda":
        return n == 3
    if t[0] == "conflicts":
        return n == 2
    if t[0] != "event":
        return false
    if n == 5:
        return true
    if n != 8 and n != 9:
        return false
    if n == 8 and not (t[5] == "daily" or t[5] == "monthly" or t[5] == "yearly"):
        return false
    if n == 9 and t[5] != "weekly":
        return false
    return t[n - 2] == "count" or t[n - 2] == "until"

def check_values(t: list[str]) -> str:
    """Check the values of a well-shaped command.

    t: the tokens.
    returns: an error message, or an empty string.
    """
    n = len(t)
    if t[0] == "event":
        if not name_ok(t[1]):
            return "bad name " + t[1]
        if date_of(t[2]) < 0:
            return "bad date " + t[2]
        if time_of(t[3]) < 0:
            return "bad time " + t[3]
        if num_of(t[4], 10080) < 0:
            return "bad duration " + t[4]
        if n >= 8:
            if t[5] == "weekly" and days_of(t[6]) < 0:
                return "bad days " + t[6]
            if t[n - 2] == "count":
                if num_of(t[n - 1], 9999) < 0:
                    return "bad count " + t[n - 1]
            elif date_of(t[n - 1]) < 0:
                return "bad date " + t[n - 1]
    elif t[0] == "cancel":
        if not name_ok(t[1]):
            return "bad name " + t[1]
        if date_of(t[2]) < 0:
            return "bad date " + t[2]
    elif t[0] == "agenda":
        if date_of(t[1]) < 0:
            return "bad date " + t[1]
        if date_of(t[2]) < 0:
            return "bad date " + t[2]
    else:
        if date_of(t[1]) < 0:
            return "bad date " + t[1]
    return ""

def gen(kind: int, sday: int, y0: int, m0: int, d0: int, mask: int, cnt: int, limit: int) -> list[int]:
    """Generate the occurrence days of an event.

    kind: 0 single, 1 daily, 2 weekly, 3 monthly, 4 yearly.
    sday: the start day number.
    y0: start year.
    m0: start month.
    d0: start day of month.
    mask: weekday mask for weekly.
    cnt: the maximum number of days.
    limit: the last allowed day number.
    returns: the days in increasing order.
    """
    var res: list[int] = []
    if kind == 0:
        res.append(sday)
        return res
    if kind == 1 or kind == 2:
        var x = sday
        while x <= limit and len(res) < cnt:
            if kind == 1 or ((mask >> (x % 7)) & 1) == 1:
                res.append(x)
            x += 1
        return res
    var y = y0
    var mo = m0
    while y <= 2100 and len(res) < cnt:
        if d0 <= dim(y, mo):
            x = daynum(y, mo, d0)
            if x > limit:
                break
            res.append(x)
        if kind == 3:
            mo += 1
            if mo > 12:
                mo = 1
                y += 1
        else:
            y += 1
    return res

def fmt(dstr: list[str], m: int) -> str:
    """Format an absolute minute.

    dstr: date strings by day number.
    m: minutes since 1900-01-01 00:00.
    returns: `YYYY-MM-DD HH:MM`.
    """
    day = m / 1440
    r = m % 1440
    h = r / 60
    mi = r % 60
    return dstr[day] + f" {h:02d}:{mi:02d}"

def main() throws IoError:
    """Run the calendar commands from stdin.

    throws IoError: stdin cannot be read.
    """
    var dstr: list[str] = []
    var ty = 1900
    var tm = 1
    var td = 1
    while ty < 2102:
        dstr.append(f"{ty:04d}-{tm:02d}-{td:02d}")
        td += 1
        if td > dim(ty, tm):
            td = 1
            tm += 1
            if tm > 12:
                tm = 1
                ty += 1
    last = daynum(2100, 12, 31)
    var names: set[str] = set()
    var o_start: list[int] = []
    var o_end: list[int] = []
    var o_name: list[str] = []
    var o_dead: list[bool] = []
    var index: dict[(str, int), int] = {}
    var bad = false
    lines = open("/dev/stdin", "r")?.lines()?
    for ln, text in enumerate(lines, 1):
        t = [w for w in text.split(" ") if w != ""]
        if len(t) == 0:
            continue
        var err = ""
        if not shape_ok(t):
            err = "bad command"
        else:
            err = check_values(t)
        n = len(t)
        if err == "":
            if t[0] == "event":
                if t[1] in names:
                    err = "duplicate event " + t[1]
                elif n >= 8 and t[n - 2] == "until" and date_of(t[n - 1]) < date_of(t[2]):
                    err = "until before start"
            elif t[0] == "cancel":
                if t[1] not in names:
                    err = "unknown event " + t[1]
                else:
                    day = date_of(t[2])
                    match index.get((t[1], day)):
                        case Some(i):
                            if o_dead[i]:
                                err = f"no occurrence {t[1]} {t[2]}"
                        case None:
                            err = f"no occurrence {t[1]} {t[2]}"
            elif t[0] == "agenda":
                if date_of(t[1]) > date_of(t[2]):
                    err = "bad range"
        if err != "":
            print(f"line {ln}: {err}")
            bad = true
            continue
        if t[0] == "event":
            sday = date_of(t[2])
            tmin = time_of(t[3])
            dur = num_of(t[4], 10080)
            var kind = 0
            var mask = 0
            var cnt = 1000000000
            var limit = last
            if n >= 8:
                if t[5] == "daily":
                    kind = 1
                elif t[5] == "weekly":
                    kind = 2
                    mask = days_of(t[6])
                elif t[5] == "monthly":
                    kind = 3
                else:
                    kind = 4
                if t[n - 2] == "count":
                    cnt = num_of(t[n - 1], 9999)
                else:
                    limit = date_of(t[n - 1])
            y0 = val(t[2], 0, 4)
            m0 = val(t[2], 5, 7)
            d0 = val(t[2], 8, 10)
            days = gen(kind, sday, y0, m0, d0, mask, cnt, limit)
            names.add(t[1])
            for x in days:
                st = x * 1440 + tmin
                o_start.append(st)
                o_end.append(st + dur)
                o_name.append(t[1])
                o_dead.append(false)
                index.set((t[1], x), len(o_start) - 1)
        elif t[0] == "cancel":
            day = date_of(t[2])
            i = index[(t[1], day)]
            o_dead[i] = true
        elif t[0] == "agenda":
            f = date_of(t[1])
            to = date_of(t[2])
            var sel: list[(int, str, int)] = []
            for i in range(len(o_start)):
                if o_dead[i]:
                    continue
                day = o_start[i] / 1440
                if day >= f and day <= to:
                    sel.append((o_start[i], o_name[i], o_end[i]))
            sel2 = sorted(sel)
            print(f"agenda {t[1]} {t[2]}: {len(sel2)}")
            for e in sel2:
                print(fmt(dstr, e[0]) + " " + fmt(dstr, e[2]) + " " + e[1])
        else:
            d = date_of(t[1])
            lo = d * 1440
            hi = lo + 1440
            var sel: list[(int, str, int)] = []
            for i in range(len(o_start)):
                if o_dead[i]:
                    continue
                if o_start[i] < hi and o_end[i] > lo:
                    sel.append((o_start[i], o_name[i], o_end[i]))
            sel2 = sorted(sel)
            var out: list[str] = []
            for i in range(len(sel2)):
                var j = i + 1
                while j < len(sel2) and sel2[j][0] < sel2[i][2]:
                    out.append(fmt(dstr, sel2[i][0]) + " " + sel2[i][1] + " overlaps " + fmt(dstr, sel2[j][0]) + " " + sel2[j][1])
                    j += 1
            print(f"conflicts {t[1]}: {len(out)}")
            for s in out:
                print(s)
    if bad:
        exit(1)
```