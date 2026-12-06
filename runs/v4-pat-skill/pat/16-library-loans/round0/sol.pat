"""Library loans simulator."""

def is_digits(s: str, lo: int, hi: int) -> bool:
    """Check s is lo..hi decimal digits.

    s: the token.
    lo: min length.
    hi: max length.
    returns: true when valid.
    """
    if len(s) < lo or len(s) > hi:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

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

def amount_cents(s: str) -> int:
    """Parse an AMOUNT token.

    s: the token.
    returns: cents, or -1 when invalid or zero.
    """
    p = s.find(".")
    if p < 1 or p > 7 or len(s) != p + 3:
        return -1
    ip = s[0:p]
    fp = s[p + 1:]
    if not is_digits(ip, 1, 7) or not is_digits(fp, 2, 2):
        return -1
    v = ip.parse_int().unwrap() * 100 + fp.parse_int().unwrap()
    if v <= 0:
        return -1
    return v

def valid(t: list[str]) -> bool:
    """Check a command line is well formed.

    t: its tokens.
    returns: true when valid.
    """
    w = t[0]
    n = len(t)
    if w == "report":
        return n == 2 and is_digits(t[1], 1, 9)
    if n < 3 or not is_digits(t[1], 1, 9):
        return false
    if w == "addbook":
        return n == 4 and is_book(t[2]) and is_digits(t[3], 1, 9) and t[3].parse_int().unwrap() >= 1
    if w == "join":
        if n == 3:
            return is_member(t[2])
        return n == 4 and is_member(t[2]) and is_digits(t[3], 1, 9) and t[3].parse_int().unwrap() >= 1
    if w == "pay":
        return n == 4 and is_member(t[2]) and amount_cents(t[3]) > 0
    if w == "borrow" or w == "return" or w == "reserve" or w == "renew":
        return n == 4 and is_member(t[2]) and is_book(t[3])
    return false

def money(c: int) -> str:
    """Format cents.

    c: cents.
    returns: text like 12.50.
    """
    return f"{c / 100}.{c % 100:02d}"

class Lib:
    """Library state.

    total: copies per book.
    shelf: shelf copies per book.
    queue: hold queue per book.
    limit: loan limit per member.
    bal: balance per member.
    loans: due day per (member, book).
    ren: renewals per (member, book).
    aside: until day per (book, member).
    """
    total: dict[str, int]
    shelf: dict[str, int]
    queue: dict[str, list[str]]
    limit: dict[str, int]
    bal: dict[str, int]
    loans: dict[(str, str), int]
    ren: dict[(str, str), int]
    aside: dict[(str, str), int]

    def free(var self, book: str, s: int):
        """Free a copy of book on day s.

        book: the book.
        s: the day.
        """
        if len(self.queue[book]) == 0:
            self.shelf[book] += 1
            return
        m = self.queue[book][0]
        var rest: list[str] = []
        for i in range(1, len(self.queue[book])):
            rest.append(self.queue[book][i])
        self.queue[book] = move rest
        self.aside[(book, m)] = s + 3
        print(f"hold {book} for {m} until {s + 3}")

    def expire(var self, day: int):
        """Run expiries before day.

        day: the current day.
        """
        while true:
            var found = false
            var bu = 0
            var bb = ""
            var bm = ""
            for k, u in self.aside.items():
                if u < day:
                    better = (not found) or u < bu or (u == bu and (k[0] < bb or (k[0] == bb and k[1] < bm)))
                    if better:
                        found = true
                        bu = u
                        bb = k[0]
                        bm = k[1]
            if not found:
                return
            print(f"expired {bb} for {bm}")
            self.aside.remove((bb, bm))
            self.free(bb, bu + 1)

    def overdue(self, m: str, day: int) -> bool:
        """Does m have an overdue loan.

        m: member.
        day: today.
        returns: true if so.
        """
        for k, d in self.loans.items():
            if k[0] == m and d < day:
                return true
        return false

    def inqueue(self, m: str, b: str) -> bool:
        """Is m queued or set aside for b.

        m: member.
        b: book.
        returns: true if so.
        """
        if (b, m) in self.aside:
            return true
        for x in self.queue[b]:
            if x == m:
                return true
        return false

    def run(var self, t: list[str], day: int) -> str:
        """Run a command.

        t: tokens.
        day: its day.
        returns: error message, or empty on success.
        """
        w = t[0]
        if w == "addbook":
            b = t[2]
            n = t[3].parse_int().unwrap()
            if b not in self.total:
                self.total[b] = 0
                self.shelf[b] = 0
                self.queue[b] = []
            self.total[b] += n
            print(f"added {b} copies {self.total[b]}")
            for _ in range(n):
                self.free(b, day)
            return ""
        if w == "join":
            m = t[2]
            if m in self.limit:
                return f"member exists {m}"
            var l = 3
            if len(t) == 4:
                l = t[3].parse_int().unwrap()
            self.limit[m] = l
            self.bal[m] = 0
            print(f"joined {m} limit {l}")
            return ""
        if w == "report":
            print(f"report day {day}")
            for m in sorted(self.limit.keys()):
                var cnt = 0
                for k in self.loans.keys():
                    if k[0] == m:
                        cnt += 1
                print(f"member {m} owes {money(self.bal[m])} loans {cnt}")
                for b in sorted(self.total.keys()):
                    if (m, b) in self.loans:
                        print(f"loan {m} {b} due {self.loans[(m, b)]} renewals {self.ren[(m, b)]}")
            for b in sorted(self.total.keys()):
                var loaned = 0
                for k in self.loans.keys():
                    if k[1] == b:
                        loaned += 1
                var asd = 0
                for k in self.aside.keys():
                    if k[0] == b:
                        asd += 1
                print(f"book {b} total {self.total[b]} shelf {self.shelf[b]} loaned {loaned} aside {asd} queue {len(self.queue[b])}")
            return ""
        m = t[2]
        if m not in self.limit:
            return f"unknown member {m}"
        if w == "pay":
            a = amount_cents(t[3])
            if a > self.bal[m]:
                return f"exceeds balance {money(self.bal[m])}"
            self.bal[m] -= a
            print(f"paid {m} {money(a)} balance {money(self.bal[m])}")
            return ""
        b = t[3]
        if b not in self.total:
            return f"unknown book {b}"
        key = (m, b)
        if w == "borrow":
            if key in self.loans:
                return "already borrowed"
            if self.bal[m] >= 300:
                return f"fees owed {money(self.bal[m])}"
            if self.overdue(m, day):
                return "overdue loan"
            var cnt = 0
            for k in self.loans.keys():
                if k[0] == m:
                    cnt += 1
            if cnt >= self.limit[m]:
                return "limit reached"
            if (b, m) in self.aside:
                self.aside.remove((b, m))
            elif self.shelf[b] > 0:
                self.shelf[b] -= 1
            else:
                return "unavailable"
            self.loans[key] = day + 14
            self.ren[key] = 0
            print(f"borrowed {m} {b} due {day + 14}")
            return ""
        if w == "return":
            if key not in self.loans:
                return "not borrowed"
            due = self.loans[key]
            var fee = 0
            if day > due:
                fee = min(500, (day - due) * 25)
            self.loans.remove(key)
            self.ren.remove(key)
            self.bal[m] += fee
            if fee > 0:
                print(f"returned {m} {b} fee {money(fee)}")
            else:
                print(f"returned {m} {b}")
            self.free(b, day)
            return ""
        if w == "renew":
            if key not in self.loans:
                return "not borrowed"
            if self.bal[m] >= 300:
                return f"fees owed {money(self.bal[m])}"
            if self.loans[key] < day:
                return "overdue loan"
            if self.ren[key] >= 2:
                return "renewal limit"
            if len(self.queue[b]) > 0:
                return "holds pending"
            self.loans[key] = day + 14
            self.ren[key] += 1
            print(f"renewed {m} {b} due {day + 14}")
            return ""
        if self.bal[m] >= 300:
            return f"fees owed {money(self.bal[m])}"
        if key in self.loans:
            return "already borrowed"
        if self.inqueue(m, b):
            return "already reserved"
        if self.shelf[b] > 0:
            return "available"
        self.queue[b].append(m)
        print(f"reserved {m} {b} position {len(self.queue[b])}")
        return ""

def main() throws IoError:
    """Read commands and simulate the library.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var lib = Lib({}, {}, {}, {}, {}, {}, {}, {})
    var cur = 0
    var bad = false
    for i, line in enumerate(lines, 1):
        t = [w for w in line.split(" ") if w != ""]
        if len(t) == 0:
            continue
        if not valid(t):
            print(f"line {i}: bad command")
            bad = true
            continue
        day = t[1].parse_int().unwrap()
        if day < cur:
            print(f"line {i}: day out of order")
            bad = true
            continue
        cur = day
        lib.expire(day)
        msg = lib.run(t, day)
        if msg != "":
            print(f"line {i}: {msg}")
            bad = true
    if bad:
        exit(1)
