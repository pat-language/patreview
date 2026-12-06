import re
import sys

LOAN_DAYS, FEE_PER_DAY, FEE_CAP, BLOCK, HOLD_DAYS, MAX_RENEWALS = 14, 25, 500, 300, 3, 2
NUM = re.compile(r"[0-9]{1,9}")
MEMBER = re.compile(r"[a-z]+")
BOOK = re.compile(r"[A-Z0-9-]+")
AMOUNT = re.compile(r"([0-9]{1,7})\.([0-9]{2})")


def money(cents):
    return f"{cents // 100}.{cents % 100:02d}"


class Member:
    def __init__(self, limit):
        self.limit = limit
        self.owed = 0
        self.loans = {}         # book -> [due, renewals]


class Book:
    def __init__(self):
        self.total = 0
        self.shelf = 0
        self.queue = []         # members waiting, in order
        self.aside = {}         # member -> last day to collect


def parse(toks):
    """Return the command's arguments with numbers converted, or None if malformed."""
    if len(toks) < 2 or not NUM.fullmatch(toks[1]):
        return None
    cmd, args = toks[0], toks[2:]
    shapes = {"addbook": [BOOK, NUM], "join": [MEMBER], "borrow": [MEMBER, BOOK],
              "return": [MEMBER, BOOK], "reserve": [MEMBER, BOOK], "renew": [MEMBER, BOOK],
              "pay": [MEMBER, AMOUNT], "report": []}
    if cmd not in shapes:
        return None
    shape = shapes[cmd]
    if cmd == "join" and len(args) == 2:
        shape = [MEMBER, NUM]
    if len(args) != len(shape) or not all(p.fullmatch(a) for p, a in zip(shape, args)):
        return None
    if shape and shape[-1] is NUM:
        args[-1] = int(args[-1])
        if args[-1] == 0:
            return None
    if cmd == "pay":
        m = AMOUNT.fullmatch(args[1])
        args[1] = int(m.group(1)) * 100 + int(m.group(2))
        if args[1] == 0:
            return None
    return cmd, int(toks[1]), args


class Library:
    def __init__(self):
        self.members, self.books = {}, {}
        self.out = []
        self.today = 0
        self.rejected = False

    def free_copy(self, code, day):
        b = self.books[code]
        if b.queue:
            m = b.queue.pop(0)
            b.aside[m] = day + HOLD_DAYS
            self.out.append(f"hold {code} for {m} until {day + HOLD_DAYS}")
        else:
            b.shelf += 1

    def expire(self, day):
        while True:
            due = [(last, code, m) for code, b in self.books.items()
                   for m, last in b.aside.items() if last < day]
            if not due:
                return
            last, code, m = min(due)
            del self.books[code].aside[m]
            self.out.append(f"expired {code} for {m}")
            self.free_copy(code, last + 1)

    def report(self, day):
        out = self.out
        out.append(f"report day {day}")
        for name in sorted(self.members):
            m = self.members[name]
            out.append(f"member {name} owes {money(m.owed)} loans {len(m.loans)}")
            for code in sorted(m.loans):
                due, ren = m.loans[code]
                out.append(f"loan {name} {code} due {due} renewals {ren}")
        for code in sorted(self.books):
            b = self.books[code]
            loaned = b.total - b.shelf - len(b.aside)
            out.append(f"book {code} total {b.total} shelf {b.shelf} loaned {loaned} "
                       f"aside {len(b.aside)} queue {len(b.queue)}")

    def run(self, cmd, day, args):
        """Return a refusal message, or None after performing the command."""
        members, books, out = self.members, self.books, self.out
        if cmd == "addbook":
            code, n = args
            books.setdefault(code, Book()).total += n
            out.append(f"added {code} copies {books[code].total}")
            for _ in range(n):
                self.free_copy(code, day)
            return None
        if cmd == "join":
            if args[0] in members:
                return f"member exists {args[0]}"
            limit = args[1] if len(args) == 2 else 3
            members[args[0]] = Member(limit)
            out.append(f"joined {args[0]} limit {limit}")
            return None
        if cmd == "report":
            self.report(day)
            return None
        name = args[0]
        if name not in members:
            return f"unknown member {name}"
        m = members[name]
        if cmd == "pay":
            if args[1] > m.owed:
                return f"exceeds balance {money(m.owed)}"
            m.owed -= args[1]
            out.append(f"paid {name} {money(args[1])} balance {money(m.owed)}")
            return None
        code = args[1]
        if code not in books:
            return f"unknown book {code}"
        b = books[code]
        if cmd == "borrow":
            if code in m.loans:
                return "already borrowed"
            if m.owed >= BLOCK:
                return f"fees owed {money(m.owed)}"
            if any(due < day for due, _ in m.loans.values()):
                return "overdue loan"
            if len(m.loans) >= m.limit:
                return "limit reached"
            if name in b.aside:
                del b.aside[name]
            elif b.shelf > 0:
                b.shelf -= 1
            else:
                return "unavailable"
            m.loans[code] = [day + LOAN_DAYS, 0]
            out.append(f"borrowed {name} {code} due {day + LOAN_DAYS}")
            return None
        if cmd == "reserve":
            if m.owed >= BLOCK:
                return f"fees owed {money(m.owed)}"
            if code in m.loans:
                return "already borrowed"
            if name in b.queue or name in b.aside:
                return "already reserved"
            if b.shelf > 0:
                return "available"
            b.queue.append(name)
            out.append(f"reserved {name} {code} position {len(b.queue)}")
            return None
        if code not in m.loans:
            return "not borrowed"
        loan = m.loans[code]
        if cmd == "return":
            late = day - loan[0]
            fee = min(FEE_CAP, late * FEE_PER_DAY) if late > 0 else 0
            m.owed += fee
            del m.loans[code]
            out.append(f"returned {name} {code}" + (f" fee {money(fee)}" if fee else ""))
            self.free_copy(code, day)
            return None
        if m.owed >= BLOCK:
            return f"fees owed {money(m.owed)}"
        if day > loan[0]:
            return "overdue loan"
        if loan[1] >= MAX_RENEWALS:
            return "renewal limit"
        if b.queue:
            return "holds pending"
        loan[0] = day + LOAN_DAYS
        loan[1] += 1
        out.append(f"renewed {name} {code} due {loan[0]}")
        return None

    def process(self, no, line):
        toks = line.split()
        if not toks:
            return
        parsed = parse(toks)
        if parsed is None:
            msg = "bad command"
        elif parsed[1] < self.today:
            msg = "day out of order"
        else:
            cmd, self.today, args = parsed
            self.expire(self.today)
            msg = self.run(cmd, self.today, args)
        if msg is not None:
            self.out.append(f"line {no}: {msg}")
            self.rejected = True


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    lib = Library()
    for no, line in enumerate(lines, 1):
        lib.process(no, line)
    sys.stdout.write("".join(l + "\n" for l in lib.out))
    sys.exit(1 if lib.rejected else 0)


if __name__ == "__main__":
    main()
