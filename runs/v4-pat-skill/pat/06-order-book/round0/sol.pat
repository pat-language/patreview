"""Limit order book matching engine."""

def heap_push(h: var list[int], v: int):
    """Push onto a min-heap.

    h: the heap.
    v: the value.
    """
    h.append(v)
    var i = len(h) - 1
    while i > 0:
        p = (i - 1) / 2
        if h[p] <= h[i]:
            break
        h.swap(p, i)
        i = p

def heap_pop(h: var list[int]):
    """Remove the minimum of a non-empty min-heap.

    h: the heap.
    """
    last = len(h) - 1
    h.swap(0, last)
    h.pop()
    n = len(h)
    var i = 0
    while true:
        l = 2 * i + 1
        r = l + 1
        var m = i
        if l < n and h[l] < h[m]:
            m = l
        if r < n and h[r] < h[m]:
            m = r
        if m == i:
            break
        h.swap(m, i)
        i = m

class Book:
    """The order book and its statistics.

    ids: order ids by index.
    side: 0 bid, 1 ask, by index.
    qty: remaining quantity by index.
    alive: whether the order rests, by index.
    levels: per side, price to queue of order indexes.
    heads: per side, price to queue head.
    counts: per side, price to number of live orders.
    heaps: per side, heap of price keys.
    resting: id to index of the resting order.
    trades: trade count.
    volume: total quantity.
    notional: total quantity times price.
    price: price by index.
    """
    ids: list[str]
    side: list[int]
    qty: list[int]
    alive: list[bool]
    levels: list[dict[int, list[int]]]
    heads: list[dict[int, int]]
    counts: list[dict[int, int]]
    heaps: list[list[int]]
    resting: dict[str, int]
    trades: int
    volume: int
    notional: int
    price: list[int]

    def best(var self, s: int) -> int:
        """Best live price on a side.

        s: the side.
        returns: the price, or -1 if the side is empty.
        """
        while len(self.heaps[s]) > 0:
            key = self.heaps[s][0]
            p = key if s == 1 else -key
            if self.counts[s][p] > 0:
                return p
            heap_pop(self.heaps[s])
            self.levels[s].remove(p)
            self.heads[s].remove(p)
            self.counts[s].remove(p)
        return -1

    def front(var self, s: int, p: int) -> int:
        """First live order at a price.

        s: the side.
        p: the price.
        returns: its index.
        """
        var h = self.heads[s][p]
        while not self.alive[self.levels[s][p][h]]:
            h += 1
        self.heads[s][p] = h
        return self.levels[s][p][h]

    def kill(var self, i: int):
        """Take an order off the book.

        i: its index.
        """
        s = self.side[i]
        self.alive[i] = false
        self.resting.remove(self.ids[i])
        # price found through the stored level scan below
        self.dec(s, i)

    def dec(var self, s: int, i: int):
        """Decrement a level count for an order.

        s: the side.
        i: the index.
        """
        p = self.price[i]
        self.counts[s][p] -= 1

    def rest(var self, s: int, id: str, q: int, p: int):
        """Rest an order.

        s: the side.
        id: its id.
        q: quantity.
        p: price.
        """
        i = len(self.ids)
        self.ids.append(id)
        self.side.append(s)
        self.qty.append(q)
        self.alive.append(true)
        self.price.append(p)
        if p not in self.levels[s]:
            self.levels[s][p] = []
            self.heads[s][p] = 0
            self.counts[s][p] = 0
            heap_push(self.heaps[s], p if s == 1 else -p)
        self.levels[s][p].append(i)
        self.counts[s][p] += 1
        self.resting[id] = i

    def do_match(var self, s: int, id: str, q: int, limit: int) -> int:
        """Match an incoming order.

        s: its side.
        id: its id.
        q: quantity.
        limit: limit price, or -1 for market.
        returns: the quantity left.
        """
        var left = q
        o = 1 - s
        while left > 0:
            p = self.best(o)
            if p < 0:
                break
            if limit >= 0 and ((s == 0 and p > limit) or (s == 1 and p < limit)):
                break
            r = self.front(o, p)
            t = min(left, self.qty[r])
            other = self.ids[r]
            if s == 0:
                print(f"TRADE buy={id} sell={other} qty={t} price={p}")
            else:
                print(f"TRADE buy={other} sell={id} qty={t} price={p}")
            self.trades += 1
            self.volume += t
            self.notional += t * p
            left -= t
            self.qty[r] -= t
            if self.qty[r] == 0:
                self.kill(r)
        return left

    def limit(var self, s: int, id: str, q: int, p: int):
        """Process a limit order.

        s: side.
        id: id.
        q: quantity.
        p: price.
        """
        left = self.do_match(s, id, q, p)
        if left > 0:
            self.rest(s, id, left, p)

    def show(self):
        """Print the book."""
        print("BOOK")
        for s in [1, 0]:
            var ps: list[int] = []
            for p in self.levels[s].keys():
                if self.counts[s][p] > 0:
                    ps.append(p)
            for p in sorted(ps, reverse = true):
                var line = "ASK" if s == 1 else "BID"
                line += f" {p}"
                q = self.levels[s][p]
                for k in range(self.heads[s][p], len(q)):
                    i = q[k]
                    if self.alive[i]:
                        line += f" {self.ids[i]}:{self.qty[i]}"
                print(line)

def valid_id(t: str) -> bool:
    """Check an id token.

    t: the token.
    returns: true if valid.
    """
    for c in t:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return len(t) > 0

def num(t: str) -> int:
    """Parse a number token.

    t: the token.
    returns: the value, or -1 if invalid.
    """
    if len(t) < 1 or len(t) > 9:
        return -1
    for c in t:
        if c < '0' or c > '9':
            return -1
    return t.parse_int().unwrap_or(-1)

def main() throws IoError:
    """Read orders and print the results.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var book = Book([], [], [], [], [{}, {}], [{}, {}], [{}, {}], [[], []], {}, 0, 0, 0, [])
    var used: set[str] = set()
    var rejected = false
    for n, line in enumerate(lines, 1):
        tk = [w for w in line.split(" ") if w != ""]
        if len(tk) == 0:
            continue
        var kind = ""
        var s = 0
        var id = ""
        var q = 0
        var p = 0
        var ok = false
        k = tk[0]
        if (k == "BUY" or k == "SELL") and len(tk) == 4:
            ok = valid_id(tk[1]) and num(tk[2]) >= 0 and num(tk[3]) >= 0
            kind = "L"
            s = 0 if k == "BUY" else 1
            if ok:
                id = tk[1]
                q = num(tk[2])
                p = num(tk[3])
        elif k == "MARKET" and len(tk) == 4 and (tk[1] == "BUY" or tk[1] == "SELL"):
            ok = valid_id(tk[2]) and num(tk[3]) >= 0
            kind = "M"
            s = 0 if tk[1] == "BUY" else 1
            if ok:
                id = tk[2]
                q = num(tk[3])
                p = 1
        elif k == "CANCEL" and len(tk) == 2:
            ok = valid_id(tk[1])
            kind = "C"
            id = tk[1]
            q = 1
            p = 1
        elif k == "MODIFY" and len(tk) == 4:
            ok = valid_id(tk[1]) and num(tk[2]) >= 0 and num(tk[3]) >= 0
            kind = "X"
            if ok:
                id = tk[1]
                q = num(tk[2])
                p = num(tk[3])
        elif k == "PRINT" and len(tk) == 1:
            book.show()
            continue
        if not ok:
            print(f"line {n}: bad command")
            rejected = true
            continue
        var msg = ""
        if q == 0:
            msg = "invalid quantity"
        elif p == 0:
            msg = "invalid price"
        elif (kind == "L" or kind == "M") and id in used:
            msg = f"duplicate id {id}"
        elif (kind == "C" or kind == "X") and id not in book.resting:
            msg = f"unknown order {id}"
        if msg != "":
            print(f"line {n}: {msg}")
            rejected = true
            continue
        if kind == "L":
            used.add(id)
            book.limit(s, id, q, p)
        elif kind == "M":
            used.add(id)
            left = book.do_match(s, id, q, -1)
            if left > 0:
                print(f"UNFILLED id={id} qty={left}")
        elif kind == "C":
            ci = book.resting[id]
            book.kill(ci)
        else:
            i = book.resting[id]
            if p == book.price[i] and q <= book.qty[i]:
                book.qty[i] = q
            else:
                side = book.side[i]
                book.kill(i)
                book.limit(side, id, q, p)
    book.show()
    print(f"TRADES {book.trades} VOLUME {book.volume} NOTIONAL {book.notional}")
    if rejected:
        exit(1)
