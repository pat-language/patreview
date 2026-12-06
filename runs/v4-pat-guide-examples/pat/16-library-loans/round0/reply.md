```pat
"""Library loans: books, members, holds, late fees."""

def money(c: int) -> str:
    """Format cents as units.

    c: the cents.
    returns: text like 12.50.
    """
    return f"{c / 100}.{c % 100:02d}"

def all_digits(s: str, lo: int, hi: int) -> bool:
    """Check that s is made of lo to hi decimal digits.

    s: the text.
    lo: minimum length.
    hi: maximum length.
    returns: true when valid.
    """
    if len(s) < lo or len(s) > hi:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def to_int(s: str) -> int:
    """Convert digits to an int.

    s: digits only.
    returns: the value.
    """
    var v = 0
    for c in s:
        v = v * 10 + (int(c) - 48)
    return v

def is_member(s: str) -> bool:
    """Check a MEMBER token.

    s: the token.
    returns: true when valid.
    """
    if len(s) == 0:
        return false
    for c in s:
        if c < 'a' or c > 'z':
            return false
    return true

def is_book(s: str) -> bool:
    """Check a BOOK token.

    s: the token.
    returns: true when valid.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '-'
        if not ok:
            return false
    return true

def amount(s: str) -> int:
    """Parse an AMOUNT token.

    s: the token.
    returns: cents, or -1 when invalid.
    """
    n = len(s)
    if n < 4 or s[n - 3] != '.':
        return -1
    ip = s[0:n - 3]
    fp = s[n - 2:]
    if not all_digits(ip, 1, 7) or not all_digits(fp, 2, 2):
        return -1
    v = to_int(ip) * 100 + to_int(fp)
    if v <= 0:
        return -1
    return v

def valid(t: list[str]) -> bool:
    """Check a command's shape.

    t: its tokens.
    returns: true when well formed.
    """
    n = len(t)
    c = t[0]
    if c == "report":
        return n == 2 and all_digits(t[1], 1, 9)
    if n < 3 or not all_digits(t[1], 1, 9):
        return false
    if c == "addbook":
        return n == 4 and is_book(t[2]) and all_digits(t[3], 1, 9) and to_int(t[3]) >= 1
    if c == "join":
        if n == 3:
            return is_member(t[2])
        return n == 4 and is_member(t[2]) and all_digits(t[3], 1, 9) and to_int(t[3]) >= 1
    if c == "borrow" or c == "return" or c == "reserve" or c == "renew":
        return n == 4 and is_member(t[2]) and is_book(t[3])
    if c == "pay":
        return n == 4 and is_member(t[2]) and amount(t[3]) > 0
    return false

class Lib:
    """The library state.

    limit: loan limit by member.
    bal: balance owed by member.
    mloans: books on loan by member.
    due: due day by loan key.
    ren: renewals by loan key.
    total: copies by book.
    shelf: shelf copies by book.
    queue: hold queue by book.
    aside: until day by set-aside key.
    day: the current day.
    """
    limit: dict[str, int]
    bal: dict[str, int]
    mloans: dict[str, list[str]]
    due: dict[str, int]
    ren: dict[str, int]
    total: dict[str, int]
    shelf: dict[str, int]
    queue: dict[str, list[str]]
    aside: dict[str, int]
    day: int

    def free(var self, book: str, d: int):
        """Free a copy on a day.

        book: the book.
        d: the day.
        """
        if len(self.queue[book]) == 0:
            self.shelf[book] += 1
        else:
            m = self.queue[book][0]
            self.queue[book] = self.queue[book][1:]
            self.aside.set(book + " " + m, d + 3)
            u = d + 3
            print(f"hold {book} for {m} until {u}")

    def aside_count(self, book: str) -> int:
        """Count set-aside copies of a book.

        book: the book.
        returns: the count.
        """
        var n = 0
        for k in self.aside.keys():
            if k.split(" ")[0] == book:
                n += 1
        return n

    def expire(var self, day: int):
        """Expire set-aside copies before a day.

        day: the current command day.
        """
        while true:
            var found = false
            var bu = 0
            var bb = ""
            var bm = ""
            for k, u in self.aside.items():
                parts = k.split(" ")
                if u >= day:
                    continue
                better = (not found) or u < bu or (u == bu and (parts[0] < bb or (parts[0] == bb and parts[1] < bm)))
                if better:
                    found = true
                    bu = u
                    bb = parts[0]
                    bm = parts[1]
            if not found:
                break
            print(f"expired {bb} for {bm}")
            self.aside.remove(bb + " " + bm)
            self.free(bb, bu + 1)

    def overdue_any(self, m: str, day: int) -> bool:
        """Whether a member has an overdue loan.

        m: the member.
        day: the day.
        returns: true when overdue.
        """
        for bk in self.mloans[m]:
            if self.due[m + " " + bk] < day:
                return true
        return false

    def borrow(var self, day: int, m: str, b: str) -> str:
        """Borrow a copy.

        day: the day.
        m: the member.
        b: the book.
        returns: an error message or empty.
        """
        if m not in self.limit:
            return f"unknown member {m}"
        if b not in self.total:
            return f"unknown book {b}"
        key = m + " " + b
        if key in self.due:
            return "already borrowed"
        bl = self.bal[m]
        if bl >= 300:
            return f"fees owed {money(bl)}"
        if self.overdue_any(m, day):
            return "overdue loan"
        if len(self.mloans[m]) >= self.limit[m]:
            return "limit reached"
        ak = b + " " + m
        if ak in self.aside:
            self.aside.remove(ak)
        elif self.shelf[b] > 0:
            self.shelf[b] -= 1
        else:
            return "unavailable"
        self.mloans[m].append(b)
        self.due.set(key, day + 14)
        self.ren.set(key, 0)
        d = day + 14
        print(f"borrowed {m} {b} due {d}")
        return ""

    def give_back(var self, day: int, m: str, b: str) -> str:
        """Return a loan.

        day: the day.
        m: the member.
        b: the book.
        returns: an error message or empty.
        """
        if m not in self.limit:
            return f"unknown member {m}"
        if b not in self.total:
            return f"unknown book {b}"
        key = m + " " + b
        if key not in self.due:
            return "not borrowed"
        dd = self.due[key]
        var fee = 0
        if day > dd:
            fee = min((day - dd) * 25, 500)
        self.bal[m] += fee
        self.mloans[m] = [x for x in self.mloans[m] if x != b]
        self.due.remove(key)
        self.ren.remove(key)
        if fee > 0:
            print(f"returned {m} {b} fee {money(fee)}")
        else:
            print(f"returned {m} {b}")
        self.free(b, day)
        return ""

    def renew(var self, day: int, m: str, b: str) -> str:
        """Renew a loan.

        day: the day.
        m: the member.
        b: the book.
        returns: an error message or empty.
        """
        if m not in self.limit:
            return f"unknown member {m}"
        if b not in self.total:
            return f"unknown book {b}"
        key = m + " " + b
        if key not in self.due:
            return "not borrowed"
        bl = self.bal[m]
        if bl >= 300:
            return f"fees owed {money(bl)}"
        if self.due[key] < day:
            return "overdue loan"
        if self.ren[key] >= 2:
            return "renewal limit"
        if len(self.queue[b]) > 0:
            return "holds pending"
        self.due[key] = day + 14
        self.ren[key] += 1
        d = day + 14
        print(f"renewed {m} {b} due {d}")
        return ""

    def reserve(var self, day: int, m: str, b: str) -> str:
        """Reserve a book.

        day: the day.
        m: the member.
        b: the book.
        returns: an error message or empty.
        """
        if m not in self.limit:
            return f"unknown member {m}"
        if b not in self.total:
            return f"unknown book {b}"
        bl = self.bal[m]
        if bl >= 300:
            return f"fees owed {money(bl)}"
        if (m + " " + b) in self.due:
            return "already borrowed"
        if self.queue[b].contains(m) or (b + " " + m) in self.aside:
            return "already reserved"
        if self.shelf[b] > 0:
            return "available"
        self.queue[b].append(m)
        p = len(self.queue[b])
        print(f"reserved {m} {b} position {p}")
        return ""

    def pay(var self, m: str, a: int) -> str:
        """Pay fees.

        m: the member.
        a: cents.
        returns: an error message or empty.
        """
        if m not in self.limit:
            return f"unknown member {m}"
        if a > self.bal[m]:
            return f"exceeds balance {money(self.bal[m])}"
        self.bal[m] -= a
        print(f"paid {m} {money(a)} balance {money(self.bal[m])}")
        return ""

    def report(self, day: int):
        """Print the state.

        day: the day.
        """
        print(f"report day {day}")
        for m in sorted(self.limit.keys()):
            ls = sorted(self.mloans[m])
            print(f"member {m} owes {money(self.bal[m])} loans {len(ls)}")
            for b in ls:
                key = m + " " + b
                print(f"loan {m} {b} due {self.due[key]} renewals {self.ren[key]}")
        for b in sorted(self.total.keys()):
            a = self.aside_count(b)
            sh = self.shelf[b]
            lo = self.total[b] - sh - a
            print(f"book {b} total {self.total[b]} shelf {sh} loaned {lo} aside {a} queue {len(self.queue[b])}")

def process(lib: var Lib, t: list[str]) -> str:
    """Process one tokenized line.

    lib: the library.
    t: the tokens.
    returns: an error message or empty.
    """
    if not valid(t):
        return "bad command"
    day = to_int(t[1])
    if day < lib.day:
        return "day out of order"
    lib.day = day
    lib.expire(day)
    c = t[0]
    if c == "report":
        lib.report(day)
        return ""
    if c == "addbook":
        b = t[2]
        n = to_int(t[3])
        if b not in lib.total:
            lib.total.set(b, 0)
            lib.shelf.set(b, 0)
            lib.queue.set(b, [])
        lib.total[b] += n
        print(f"added {b} copies {lib.total[b]}")
        for _ in range(n):
            lib.free(b, day)
        return ""
    if c == "join":
        m = t[2]
        if m in lib.limit:
            return f"member exists {m}"
        var l = 3
        if len(t) == 4:
            l = to_int(t[3])
        lib.limit.set(m, l)
        lib.bal.set(m, 0)
        lib.mloans.set(m, [])
        print(f"joined {m} limit {l}")
        return ""
    if c == "borrow":
        return lib.borrow(day, t[2], t[3])
    if c == "return":
        return lib.give_back(day, t[2], t[3])
    if c == "renew":
        return lib.renew(day, t[2], t[3])
    if c == "reserve":
        return lib.reserve(day, t[2], t[3])
    return lib.pay(t[2], amount(t[3]))

def main() throws IoError:
    """Read commands from stdin and run the library.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    var lib = Lib({}, {}, {}, {}, {}, {}, {}, {}, {}, 0)
    var bad = false
    var i = 0
    for line in text.split("\n"):
        i += 1
        t = [w for w in line.split(" ") if w != ""]
        if len(t) == 0:
            continue
        msg = process(lib, t)
        if msg != "":
            print(f"line {i}: {msg}")
            bad = true
    if bad:
        exit(1)
```