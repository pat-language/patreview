The bug was in `validate`: for `weekly`, the DAYS token is the 7th token (`t[6]`), but I checked `t[5]`, which is the word `weekly`. Every weekly event was rejected with `bad days weekly`. I fixed that one line and did not re-run anything, since I can't run code here.

```pat
"""Calendar of recurring events."""

def is_leap(y: int) -> bool:
    """Leap year test.

    y: the year.
    returns: true for a leap year.
    """
    return (y % 4 == 0 and y % 100 != 0) or y % 400 == 0

def dim(y: int, m: int) -> int:
    """Days in a month.

    y: the year.
    m: the month.
    returns: the day count.
    """
    var ds = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if m == 2 and is_leap(y):
        return 29
    return ds[m - 1]

def ymd_to_day(y: int, m: int, d: int) -> int:
    """Day index since 1900-01-01.

    y: the year.
    m: the month.
    d: the day.
    returns: the index.
    """
    var t = 0
    for yy in range(1900, y):
        t += 366 if is_leap(yy) else 365
    for mm in range(1, m):
        t += dim(y, mm)
    return t + d - 1

def day_to_ymd(n: int) -> int:
    """Day index to y*10000+m*100+d.

    n: the index.
    returns: the code.
    """
    var y = 1900
    var r = n
    while true:
        var yl = 366 if is_leap(y) else 365
        if r < yl:
            break
        r -= yl
        y += 1
    var m = 1
    while r >= dim(y, m):
        r -= dim(y, m)
        m += 1
    return y * 10000 + m * 100 + r + 1

def day_to_str(n: int) -> str:
    """Day index to text.

    n: the index.
    returns: YYYY-MM-DD.
    """
    var c = day_to_ymd(n)
    var y = c / 10000
    var m = (c / 100) % 100
    var d = c % 100
    return f"{y}-{m:02d}-{d:02d}"

def fmt_dt(mins: int) -> str:
    """Minutes since 1900-01-01 to text.

    mins: the minutes.
    returns: YYYY-MM-DD HH:MM.
    """
    var day = mins / 1440
    var r = mins % 1440
    var h = r / 60
    var mi = r % 60
    return f"{day_to_str(day)} {h:02d}:{mi:02d}"

def is_digits(s: str) -> bool:
    """All characters are digits and s is non-empty.

    s: the text.
    returns: the answer.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def num(s: str) -> int:
    """Digits to int.

    s: digits.
    returns: the value.
    """
    return s.parse_int().unwrap()

def parse_date(s: str) -> int:
    """Parse a date.

    s: the token.
    returns: day index or -1.
    """
    if len(s) != 10:
        return -1
    if s[4] != '-' or s[7] != '-':
        return -1
    var a = s[0:4]
    var b = s[5:7]
    var c = s[8:10]
    if not (is_digits(a) and is_digits(b) and is_digits(c)):
        return -1
    var y = num(a)
    var m = num(b)
    var d = num(c)
    if y < 1900 or y > 2100 or m < 1 or m > 12:
        return -1
    if d < 1 or d > dim(y, m):
        return -1
    return ymd_to_day(y, m, d)

def parse_time(s: str) -> int:
    """Parse a time.

    s: the token.
    returns: minutes or -1.
    """
    if len(s) != 5 or s[2] != ':':
        return -1
    var a = s[0:2]
    var b = s[3:5]
    if not (is_digits(a) and is_digits(b)):
        return -1
    var h = num(a)
    var m = num(b)
    if h > 23 or m > 59:
        return -1
    return h * 60 + m

def parse_bounded(s: str, hi: int) -> int:
    """Parse a number without leading zero in 1..hi.

    s: the token.
    hi: the maximum.
    returns: value or -1.
    """
    if not is_digits(s) or s[0] == '0' or len(s) > 5:
        return -1
    var v = num(s)
    if v < 1 or v > hi:
        return -1
    return v

def parse_days(s: str) -> int:
    """Parse weekday codes.

    s: the token.
    returns: bit mask or -1.
    """
    var codes = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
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

def valid_name(s: str) -> bool:
    """Name check.

    s: the token.
    returns: the answer.
    """
    if len(s) == 0:
        return false
    for c in s:
        var ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def validate(t: list[str]) -> str:
    """Shape and value checks.

    t: the tokens.
    returns: an error message, or empty.
    """
    var n = len(t)
    var c = t[0]
    if c == "event":
        var ok = n == 5
        if n == 8 and (t[5] == "daily" or t[5] == "monthly" or t[5] == "yearly"):
            ok = true
        if n == 9 and t[5] == "weekly":
            ok = true
        if ok and n >= 8 and not (t[n - 2] == "count" or t[n - 2] == "until"):
            ok = false
        if not ok:
            return "bad command"
        if not valid_name(t[1]):
            return "bad name " + t[1]
        if parse_date(t[2]) < 0:
            return "bad date " + t[2]
        if parse_time(t[3]) < 0:
            return "bad time " + t[3]
        if parse_bounded(t[4], 10080) < 0:
            return "bad duration " + t[4]
        if n == 9 and parse_days(t[6]) < 0:
            return "bad days " + t[6]
        if n >= 8:
            if t[n - 2] == "count":
                if parse_bounded(t[n - 1], 9999) < 0:
                    return "bad count " + t[n - 1]
            elif parse_date(t[n - 1]) < 0:
                return "bad date " + t[n - 1]
        return ""
    if c == "cancel":
        if n != 3:
            return "bad command"
        if not valid_name(t[1]):
            return "bad name " + t[1]
        if parse_date(t[2]) < 0:
            return "bad date " + t[2]
        return ""
    if c == "agenda":
        if n != 3:
            return "bad command"
        if parse_date(t[1]) < 0:
            return "bad date " + t[1]
        if parse_date(t[2]) < 0:
            return "bad date " + t[2]
        return ""
    if c == "conflicts":
        if n != 2:
            return "bad command"
        if parse_date(t[1]) < 0:
            return "bad date " + t[1]
        return ""
    return "bad command"

def gen(kind: int, d0: int, mask: int, cap: int, maxn: int) -> list[int]:
    """Generate occurrence days.

    kind: 0 single, 1 daily, 2 weekly, 3 monthly, 4 yearly.
    d0: start day.
    mask: weekday mask.
    cap: last allowed day.
    maxn: maximum number of occurrences.
    returns: the days.
    """
    var out: list[int] = []
    if kind == 0:
        out.append(d0)
        return out
    if kind == 1 or kind == 2:
        var d = d0
        while d <= cap and len(out) < maxn:
            if kind == 1 or ((mask >> (d % 7)) & 1) == 1:
                out.append(d)
            d += 1
        return out
    var code = day_to_ymd(d0)
    var y = code / 10000
    var m = (code / 100) % 100
    var dd = code % 100
    if kind == 3:
        var yy = y
        var mm = m
        while yy <= 2100:
            if dd <= dim(yy, mm):
                var x = ymd_to_day(yy, mm, dd)
                if x > cap or len(out) >= maxn:
                    break
                out.append(x)
            mm += 1
            if mm == 13:
                mm = 1
                yy += 1
    else:
        for yy in range(y, 2101):
            if dd <= dim(yy, m):
                var x = ymd_to_day(yy, m, dd)
                if x > cap or len(out) >= maxn:
                    break
                out.append(x)
    return out

def main() -> int:
    """Run the calendar."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var maxd = ymd_to_day(2100, 12, 31)
    var starts: list[int] = []
    var ends: list[int] = []
    var names: list[str] = []
    var dead: list[bool] = []
    var events: dict[str, int] = {}
    var occidx: dict[str, int] = {}
    var bad = false
    var ln = 0
    for line in text.split("\n"):
        ln += 1
        var t: list[str] = []
        for p in line.split(" "):
            if len(p) > 0:
                t.append(p)
        if len(t) == 0:
            continue
        var err = validate(t)
        if err == "":
            var c = t[0]
            if c == "event":
                var n = len(t)
                var name = t[1]
                var d0 = parse_date(t[2])
                if events.contains(name):
                    err = "duplicate event " + name
                elif n >= 8 and t[n - 2] == "until" and parse_date(t[n - 1]) < d0:
                    err = "until before start"
                else:
                    var tm = parse_time(t[3])
                    var dur = parse_bounded(t[4], 10080)
                    var kind = 0
                    var mask = 0
                    var cap = maxd
                    var maxn = 1000000
                    if n >= 8:
                        var r = t[5]
                        if r == "daily":
                            kind = 1
                        elif r == "weekly":
                            kind = 2
                            mask = parse_days(t[6])
                        elif r == "monthly":
                            kind = 3
                        else:
                            kind = 4
                        if t[n - 2] == "count":
                            maxn = parse_bounded(t[n - 1], 9999)
                        else:
                            cap = min(parse_date(t[n - 1]), maxd)
                    var days = gen(kind, d0, mask, cap, maxn)
                    events.set(name, 1)
                    for d in days:
                        var s = d * 1440 + tm
                        occidx.set(f"{name} {d}", len(starts))
                        starts.append(s)
                        ends.append(s + dur)
                        names.append(name)
                        dead.append(false)
            elif c == "cancel":
                var name = t[1]
                var d = parse_date(t[2])
                if not events.contains(name):
                    err = "unknown event " + name
                else:
                    var o = occidx.get(f"{name} {d}")
                    if o.is_none():
                        err = "no occurrence " + name + " " + t[2]
                    else:
                        var i = o.unwrap()
                        if dead[i]:
                            err = "no occurrence " + name + " " + t[2]
                        else:
                            dead[i] = true
            elif c == "agenda":
                var f = parse_date(t[1])
                var to = parse_date(t[2])
                if f > to:
                    err = "bad range"
                else:
                    var items: list[tuple[int, str, int]] = []
                    for i in range(len(starts)):
                        if not dead[i]:
                            var day = starts[i] / 1440
                            if day >= f and day <= to:
                                items.append((starts[i], names[i], ends[i]))
                    items.sort()
                    print(f"agenda {t[1]} {t[2]}: {len(items)}")
                    for it in items:
                        print(f"{fmt_dt(it[0])} {fmt_dt(it[2])} {it[1]}")
            else:
                var d = parse_date(t[1])
                var lo = d * 1440
                var hi = lo + 1440
                var items: list[tuple[int, str, int]] = []
                for i in range(len(starts)):
                    if not dead[i] and starts[i] < hi and ends[i] > lo:
                        items.append((starts[i], names[i], ends[i]))
                items.sort()
                var lines: list[str] = []
                for i in range(len(items)):
                    var j = i + 1
                    while j < len(items) and items[j][0] < items[i][2]:
                        lines.append(f"{fmt_dt(items[i][0])} {items[i][1]} overlaps {fmt_dt(items[j][0])} {items[j][1]}")
                        j += 1
                print(f"conflicts {t[1]}: {len(lines)}")
                for l in lines:
                    print(l)
        if err != "":
            bad = true
            print(f"line {ln}: {err}")
    return 1 if bad else 0
```