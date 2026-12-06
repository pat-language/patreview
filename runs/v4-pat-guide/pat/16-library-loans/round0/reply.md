```pat
"""Library loans: books, members, holds, late fees."""

class Lib:
    """The library state.

    total: copies per book.
    shelf: shelf copies per book.
    queues: hold queue per book.
    limits: loan limit per member.
    balance: balance owed per member, in cents.
    due: due day per loan, keyed `member book`.
    ren: renewal count per loan.
    aside: until day per set-aside copy, keyed `book member`.
    cur: the current day.
    failed: whether a line was rejected or refused.
    """
    total: dict[str, int]
    shelf: dict[str, int]
    queues: dict[str, list[str]]
    limits: dict[str, int]
    balance: dict[str, int]
    due: dict[str, int]
    ren: dict[str, int]
    aside: dict[str, int]
    cur: int
    failed: bool

    def fail(var self, n: int, msg: str):
        """Report a rejected or refused line.

        n: the line number.
        msg: the message.
        """
        self.failed = true
        print(f"line {n}: {msg}")

    def free(var self, book: str, day: int):
        """Free a copy of a book.

        book: the book.
        day: the day it is freed.
        """
        cnt = len(self.queues[book])
        if cnt == 0:
            self.shelf[book] += 1
            return
        first = self.queues[book][0]
        var nq: list[str] = []
        for i in range(1, cnt):
            nq.append(self.queues[book][i])
        self.queues[book] = move nq
        self.aside[f"{book} {first}"] = day + 3
        print(f"hold {book} for {first} until {day + 3}")

    def member_books(self, m: str) -> list[str]:
        """The books a member has on loan, sorted.

        m: the member.
        returns: the books.
        """
        var res: list[str] = []
        for k in self.due.keys():
            parts = k.split(" ")
            if parts[0] == m:
                res.append(parts[1])
        res.sort()
        return res

    def overdue(self, m: str, day: int) -> bool:
        """Whether any loan of the member is overdue.

        m: the member.
        day: the day.
        returns: true if overdue.
        """
        for b in self.member_books(m):
            if self.due[f"{m} {b}"] < day:
                return true
        return false

    def expire(var self, day: int):
        """Expire set-aside copies before a day.

        day: the day of the command.
        """
        while true:
            var found = false
            var bu = 0
            var bb = ""
            var bm = ""
            for k in self.aside.keys():
                u = self.aside[k]
                if u < day:
                    parts = k.split(" ")
                    b = parts[0]
                    m = parts[1]
                    if (not found) or u < bu or (u == bu and (b < bb or (b == bb and m < bm))):
                        found = true
                        bu = u
                        bb = b
                        bm = m
            if not found:
                break
            print(f"expired {bb} for {bm}")
            self.aside.remove(f"{bb} {bm}")
            self.free(bb, bu + 1)

    def run(var self, n: int, toks: list[str]):
        """Run a validated command.

        n: the line number.
        toks: its tokens.
        """
        cmd = toks[0]
        day = num(toks[1])
        if day < self.cur:
            self.fail(n, "day out of order")
            return
        self.cur = day
        self.expire(day)
        if cmd == "report":
            print(f"report day {day}")
            var ms = self.limits.keys()
            ms.sort()
            var bks = self.total.keys()
            bks.sort()
            for m in ms:
                bl = self.member_books(m)
                print(f"member {m} owes {money(self.balance[m])} loans {len(bl)}")
                for b in bl:
                    k = f"{m} {b}"
                    print(f"loan {m} {b} due {self.due[k]} renewals {self.ren[k]}")
            for b in bks:
                var loaned = 0
                for k in self.due.keys():
                    if k.split(" ")[1] == b:
                        loaned += 1
                var asd = 0
                for k in self.aside.keys():
                    if k.split(" ")[0] == b:
                        asd += 1
                print(f"book {b} total {self.total[b]} shelf {self.shelf[b]} loaned {loaned} aside {asd} queue {len(self.queues[b])}")
            return
        if cmd == "addbook":
            book = toks[2]
            c = num(toks[3])
            if not (book in self.total):
                self.total[book] = 0
                self.shelf[book] = 0
                var q0: list[str] = []
                self.queues[book] = move q0
            self.total[book] += c
            print(f"added {book} copies {self.total[book]}")
            var r = c
            while r > 0 and len(self.queues[book]) > 0:
                self.free(book, day)
                r -= 1
            self.shelf[book] += r
            return
        m = toks[2]
        if cmd == "join":
            if m in self.limits:
                self.fail(n, f"member exists {m}")
                return
            var lim = 3
            if len(toks) == 4:
                lim = num(toks[3])
            self.limits[m] = lim
            self.balance[m] = 0
            print(f"joined {m} limit {lim}")
            return
        if not (m in self.limits):
            self.fail(n, f"unknown member {m}")
            return
        if cmd == "pay":
            a = cents(toks[3])
            if a > self.balance[m]:
                self.fail(n, f"exceeds balance {money(self.balance[m])}")
                return
            self.balance[m] -= a
            print(f"paid {m} {money(a)} balance {money(self.balance[m])}")
            return
        book = toks[3]
        if not (book in self.total):
            self.fail(n, f"unknown book {book}")
            return
        key = f"{m} {book}"
        akey = f"{book} {m}"
        blocked = self.balance[m] >= 300
        if cmd == "borrow":
            if key in self.due:
                self.fail(n, "already borrowed")
                return
            if blocked:
                self.fail(n, f"fees owed {money(self.balance[m])}")
                return
            if self.overdue(m, day):
                self.fail(n, "overdue loan")
                return
            if len(self.member_books(m)) >= self.limits[m]:
                self.fail(n, "limit reached")
                return
            if akey in self.aside:
                self.aside.remove(akey)
            elif self.shelf[book] > 0:
                self.shelf[book] -= 1
            else:
                self.fail(n, "unavailable")
                return
            self.due[key] = day + 14
            self.ren[key] = 0
            print(f"borrowed {m} {book} due {day + 14}")
        elif cmd == "return":
            if not (key in self.due):
                self.fail(n, "not borrowed")
                return
            d = day - self.due[key]
            var fee = 0
            if d > 0:
                fee = min(25 * d, 500)
            self.balance[m] += fee
            self.due.remove(key)
            self.ren.remove(key)
            if fee != 0:
                print(f"returned {m} {book} fee {money(fee)}")
            else:
                print(f"returned {m} {book}")
            self.free(book, day)
        elif cmd == "renew":
            if not (key in self.due):
                self.fail(n, "not borrowed")
                return
            if blocked:
                self.fail(n, f"fees owed {money(self.balance[m])}")
                return
            if self.due[key] < day:
                self.fail(n, "overdue loan")
                return
            if self.ren[key] >= 2:
                self.fail(n, "renewal limit")
                return
            if len(self.queues[book]) > 0:
                self.fail(n, "holds pending")
                return
            self.due[key] = day + 14
            self.ren[key] += 1
            print(f"renewed {m} {book} due {day + 14}")
        elif cmd == "reserve":
            if blocked:
                self.fail(n, f"fees owed {money(self.balance[m])}")
                return
            if key in self.due:
                self.fail(n, "already borrowed")
                return
            if (m in self.queues[book]) or (akey in self.aside):
                self.fail(n, "already reserved")
                return
            if self.shelf[book] > 0:
                self.fail(n, "available")
                return
            self.queues[book].append(m)
            print(f"reserved {m} {book} position {len(self.queues[book])}")

def money(c: int) -> str:
    """Format cents as units.

    c: the cents.
    returns: text like 12.50.
    """
    return f"{c / 100}.{c % 100:02d}"

def num(s: str) -> int:
    """Parse a digit string.

    s: digits only.
    returns: the value.
    """
    var v = 0
    for c in s:
        v = v * 10 + (int(c) - 48)
    return v

def is_digit(c: char) -> bool:
    """Whether a char is a decimal digit.

    c: the char.
    returns: true if a digit.
    """
    return c >= '0' and c <= '9'

def digits(s: str, lo: int, hi: int) -> bool:
    """Whether s is all digits with a length in range.

    s: the text.
    lo: min length.
    hi: max length.
    returns: true if so.
    """
    if len(s) < lo or len(s) > hi:
        return false
    for c in s:
        if not is_digit(c):
            return false
    return true

def is_member(s: str) -> bool:
    """Whether s is a MEMBER token.

    s: the text.
    returns: true if so.
    """
    if len(s) == 0:
        return false
    for c in s:
        if not (c >= 'a' and c <= 'z'):
            return false
    return true

def is_book(s: str) -> bool:
    """Whether s is a BOOK token.

    s: the text.
    returns: true if so.
    """
    if len(s) == 0:
        return false
    for c in s:
        if not ((c >= 'A' and c <= 'Z') or is_digit(c) or c == '-'):
            return false
    return true

def is_amount(s: str) -> bool:
    """Whether s is an AMOUNT token.

    s: the text.
    returns: true if so.
    """
    parts = s.split(".")
    if len(parts) != 2:
        return false
    if not digits(parts[0], 1, 7):
        return false
    if not digits(parts[1], 2, 2):
        return false
    return cents(s) > 0

def cents(s: str) -> int:
    """Parse a valid amount into cents.

    s: the amount text.
    returns: the cents.
    """
    parts = s.split(".")
    return num(parts[0]) * 100 + num(parts[1])

def valid(toks: list[str]) -> bool:
    """Whether a token list is a well-formed command.

    toks: the tokens.
    returns: true if well-formed.
    """
    n = len(toks)
    if n < 2:
        return false
    cmd = toks[0]
    if not digits(toks[1], 1, 9):
        return false
    if cmd == "report":
        return n == 2
    if cmd == "addbook":
        if n != 4:
            return false
        if not is_book(toks[2]):
            return false
        return digits(toks[3], 1, 9) and num(toks[3]) >= 1
    if cmd == "join":
        if n != 3 and n != 4:
            return false
        if not is_member(toks[2]):
            return false
        if n == 3:
            return true
        return digits(toks[3], 1, 9) and num(toks[3]) >= 1
    if cmd == "borrow" or cmd == "return" or cmd == "reserve" or cmd == "renew":
        if n != 4:
            return false
        return is_member(toks[2]) and is_book(toks[3])
    if cmd == "pay":
        if n != 4:
            return false
        return is_member(toks[2]) and is_amount(toks[3])
    return false

def main() throws IoError:
    """Read commands from stdin and run the library.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var total: dict[str, int] = {}
    var shelf: dict[str, int] = {}
    var queues: dict[str, list[str]] = {}
    var limits: dict[str, int] = {}
    var balance: dict[str, int] = {}
    var due: dict[str, int] = {}
    var ren: dict[str, int] = {}
    var aside: dict[str, int] = {}
    var lib = Lib(move total, move shelf, move queues, move limits, move balance, move due, move ren, move aside, 0, false)
    for i, line in enumerate(lines, 1):
        toks = [w for w in line.split(" ") if w != ""]
        if len(toks) == 0:
            continue
        if not valid(toks):
            lib.fail(i, "bad command")
            continue
        lib.run(i, toks)
    if lib.failed:
        exit(1)
```