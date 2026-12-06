import re
import sys

ID = re.compile(r"[A-Za-z0-9_]+")
NUM = re.compile(r"[0-9]{1,9}")
SHAPES = {"BUY": "inn", "SELL": "inn", "CANCEL": "i", "MODIFY": "inn", "PRINT": ""}


class Book:
    def __init__(self):
        self.levels = {"BUY": {}, "SELL": {}}  # side -> price -> {id: qty} in time order
        self.resting = {}  # id -> (side, price)
        self.used = set()
        self.trades = self.volume = self.notional = 0
        self.out = []

    def best(self, side):
        lv = self.levels[side]
        if not lv:
            return None
        return max(lv) if side == "BUY" else min(lv)

    def match(self, side, oid, qty, limit):
        """Match an incoming order against the opposite side; returns the unfilled quantity."""
        other = "SELL" if side == "BUY" else "BUY"
        while qty > 0:
            p = self.best(other)
            if p is None or (limit is not None and (p > limit if side == "BUY" else p < limit)):
                break
            level = self.levels[other][p]
            rid = next(iter(level))
            q = min(qty, level[rid])
            qty -= q
            level[rid] -= q
            buy, sell = (oid, rid) if side == "BUY" else (rid, oid)
            self.out.append(f"TRADE buy={buy} sell={sell} qty={q} price={p}")
            self.trades += 1
            self.volume += q
            self.notional += q * p
            if level[rid] == 0:
                del level[rid]
                del self.resting[rid]
                if not level:
                    del self.levels[other][p]
        return qty

    def limit(self, side, oid, qty, price):
        left = self.match(side, oid, qty, price)
        if left:
            self.levels[side].setdefault(price, {})[oid] = left
            self.resting[oid] = (side, price)

    def remove(self, oid):
        side, price = self.resting.pop(oid)
        level = self.levels[side][price]
        qty = level.pop(oid)
        if not level:
            del self.levels[side][price]
        return side, price, qty

    def show(self):
        self.out.append("BOOK")
        for side in ("SELL", "BUY"):
            for p in sorted(self.levels[side], reverse=True):
                orders = " ".join(f"{i}:{q}" for i, q in self.levels[side][p].items())
                self.out.append(f"{'ASK' if side == 'SELL' else 'BID'} {p} {orders}")


def parse(toks):
    """Returns (command, args) or None for a malformed line."""
    if toks and toks[0] == "MARKET":
        if len(toks) != 4 or toks[1] not in ("BUY", "SELL"):
            return None
        cmd, toks, shape = "MARKET " + toks[1], toks[2:], "in"
    elif toks and toks[0] in SHAPES:
        cmd, toks, shape = toks[0], toks[1:], SHAPES[toks[0]]
    else:
        return None
    if len(toks) != len(shape):
        return None
    args = []
    for t, s in zip(toks, shape):
        if s == "i" and ID.fullmatch(t):
            args.append(t)
        elif s == "n" and NUM.fullmatch(t):
            args.append(int(t))
        else:
            return None
    return cmd, args


def execute(book, cmd, args):
    """Applies one well-formed command; returns a rejection message or None."""
    if len(args) > 1 and args[1] == 0:
        return "invalid quantity"
    if len(args) > 2 and args[2] == 0:
        return "invalid price"
    oid = args[0] if args else None
    if cmd in ("BUY", "SELL") or cmd.startswith("MARKET"):
        if oid in book.used:
            return f"duplicate id {oid}"
        book.used.add(oid)
        if cmd.startswith("MARKET"):
            left = book.match(cmd.split()[1], oid, args[1], None)
            if left:
                book.out.append(f"UNFILLED id={oid} qty={left}")
        else:
            book.limit(cmd, oid, args[1], args[2])
    elif cmd in ("CANCEL", "MODIFY"):
        if oid not in book.resting:
            return f"unknown order {oid}"
        if cmd == "CANCEL":
            book.remove(oid)
            return None
        side, price = book.resting[oid]
        qty = book.levels[side][price][oid]
        if args[2] == price and args[1] <= qty:
            book.levels[side][price][oid] = args[1]
        else:
            book.remove(oid)
            book.limit(side, oid, args[1], args[2])
    else:
        book.show()
    return None


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    book = Book()
    rejected = False
    for no, line in enumerate(lines, 1):
        toks = line.split()
        if not toks:
            continue
        parsed = parse(toks)
        err = "bad command" if parsed is None else execute(book, *parsed)
        if err:
            book.out.append(f"line {no}: {err}")
            rejected = True
    book.show()
    book.out.append(f"TRADES {book.trades} VOLUME {book.volume} NOTIONAL {book.notional}")
    sys.stdout.write("".join(l + "\n" for l in book.out))
    sys.exit(1 if rejected else 0)


if __name__ == "__main__":
    main()
