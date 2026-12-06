```pat
"""Limit order book matching engine."""

MASK = 1048576
MAXP = 999999999

def is_id(s: str) -> bool:
    """Tell whether a token is a valid id.

    s: the token.
    returns: true if it is one or more of A-Z a-z 0-9 _.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = ('a' <= c and c <= 'z') or ('A' <= c and c <= 'Z') or ('0' <= c and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def is_num(s: str) -> bool:
    """Tell whether a token is one to nine decimal digits.

    s: the token.
    returns: true if it is.
    """
    if len(s) == 0 or len(s) > 9:
        return false
    for c in s:
        if not ('0' <= c and c <= '9'):
            return false
    return true

def heap_push(h: var list[int], k: int):
    """Push a key on a min-heap.

    h: the heap.
    k: the key.
    """
    h.append(k)
    var i = len(h) - 1
    while i > 0:
        p = (i - 1) / 2
        if h[p] > h[i]:
            h.swap(p, i)
            i = p
        else:
            break

def heap_pop(h: var list[int]):
    """Remove the smallest key of a min-heap.

    h: the heap, not empty.
    """
    last = h.pop().unwrap()
    n = len(h)
    if n == 0:
        return
    h[0] = last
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

    side: side of each record, 0 buy, 1 sell.
    price: price of each record.
    qty: remaining quantity of each record.
    alive: 1 while the record rests.
    ids: the id of each record.
    bids: heap of bid keys.
    asks: heap of ask keys.
    resting: id to record of resting orders.
    used: ids already used.
    trades: number of trades.
    volume: traded quantity.
    notional: sum of qty times price.
    bad: number of rejected lines.
    """
    side: list[int] = []
    price: list[int] = []
    qty: list[int] = []
    alive: list[int] = []
    ids: list[str] = []
    bids: list[int] = []
    asks: list[int] = []
    resting: dict[str, int] = {}
    used: set[str] = set()
    trades: int = 0
    volume: int = 0
    notional: int = 0
    bad: int = 0

    def reject(var self, no: int, msg: str):
        """Report a rejected line.

        no: the line number.
        msg: the message.
        """
        self.bad += 1
        print(f"line {no}: {msg}")

    def best(var self, opp: int) -> int:
        """Find the best resting record on a side.

        opp: 0 for bids, 1 for asks.
        returns: its record index, or -1.
        """
        if opp == 1:
            while len(self.asks) > 0:
                idx = self.asks[0] % MASK
                if self.alive[idx] == 1:
                    return idx
                heap_pop(self.asks)
            return -1
        while len(self.bids) > 0:
            idx = self.bids[0] % MASK
            if self.alive[idx] == 1:
                return idx
            heap_pop(self.bids)
        return -1

    def add(var self, side: int, id: str, qty: int, price: int, market: bool):
        """Match an incoming order, then rest or report the rest.

        side: 0 buy, 1 sell.
        id: the order id.
        qty: the quantity.
        price: the limit price.
        market: true for a market order.
        """
        var rem = qty
        while rem > 0:
            j = self.best(1 - side)
            if j < 0:
                break
            pp = self.price[j]
            if not market:
                if side == 0 and pp > price:
                    break
                if side == 1 and pp < price:
                    break
            var t = rem
            if self.qty[j] < t:
                t = self.qty[j]
            self.qty[j] -= t
            rem -= t
            self.trades += 1
            self.volume += t
            self.notional += t * pp
            if side == 0:
                print(f"TRADE buy={id} sell={self.ids[j]} qty={t} price={pp}")
            else:
                print(f"TRADE buy={self.ids[j]} sell={id} qty={t} price={pp}")
            if self.qty[j] == 0:
                self.alive[j] = 0
                self.resting.remove(self.ids[j])
        if rem > 0:
            if market:
                print(f"UNFILLED id={id} qty={rem}")
            else:
                idx = len(self.alive)
                self.side.append(side)
                self.price.append(price)
                self.qty.append(rem)
                self.alive.append(1)
                self.ids.append(id)
                self.resting.set(id, idx)
                if side == 0:
                    heap_push(self.bids, (MAXP - price) * MASK + idx)
                else:
                    heap_push(self.asks, price * MASK + idx)

    def levels(self, side: int, label: str):
        """Print the levels of one side.

        side: 0 bids, 1 asks.
        label: ASK or BID.
        """
        var keys: list[int] = []
        for i in range(len(self.alive)):
            if self.alive[i] == 1 and self.side[i] == side:
                keys.append((MAXP - self.price[i]) * MASK + i)
        keys.sort()
        if side == 1:
            pass
        var cur = -1
        var line = ""
        for k in keys:
            i = k % MASK
            p = self.price[i]
            if p != cur:
                if cur >= 0:
                    print(line)
                line = f"{label} {p}"
                cur = p
            line = line + f" {self.ids[i]}:{self.qty[i]}"
        if cur >= 0:
            print(line)

    def show(self):
        """Print the book."""
        print("BOOK")
        self.levels(1, "ASK")
        self.levels(0, "BID")

    def run(var self, no: int, line: str):
        """Process one input line.

        no: the line number.
        line: its text.
        """
        var toks: list[str] = []
        for t in line.split(" "):
            if len(t) > 0:
                toks.append(t)
        n = len(toks)
        if n == 0:
            return
        cmd = toks[0]
        if cmd == "PRINT":
            if n == 1:
                self.show()
            else:
                self.reject(no, "bad command")
            return
        if cmd == "BUY" or cmd == "SELL":
            if n != 4 or not is_id(toks[1]) or not is_num(toks[2]) or not is_num(toks[3]):
                self.reject(no, "bad command")
                return
            id = toks[1]
            q = toks[2].parse_int().unwrap()
            p = toks[3].parse_int().unwrap()
            if q == 0:
                self.reject(no, "invalid quantity")
                return
            if p == 0:
                self.reject(no, "invalid price")
                return
            if self.used.contains(id):
                self.reject(no, f"duplicate id {id}")
                return
            self.used.add(id)
            s = 0 if cmd == "BUY" else 1
            self.add(s, id, q, p, false)
            return
        if cmd == "MARKET":
            if n != 4 or not (toks[1] == "BUY" or toks[1] == "SELL") or not is_id(toks[2]) or not is_num(toks[3]):
                self.reject(no, "bad command")
                return
            id = toks[2]
            q = toks[3].parse_int().unwrap()
            if q == 0:
                self.reject(no, "invalid quantity")
                return
            if self.used.contains(id):
                self.reject(no, f"duplicate id {id}")
                return
            self.used.add(id)
            s = 0 if toks[1] == "BUY" else 1
            self.add(s, id, q, 0, true)
            return
        if cmd == "CANCEL":
            if n != 2 or not is_id(toks[1]):
                self.reject(no, "bad command")
                return
            id = toks[1]
            if not self.resting.contains(id):
                self.reject(no, f"unknown order {id}")
                return
            i = self.resting.get(id).unwrap()
            self.alive[i] = 0
            self.resting.remove(id)
            return
        if cmd == "MODIFY":
            if n != 4 or not is_id(toks[1]) or not is_num(toks[2]) or not is_num(toks[3]):
                self.reject(no, "bad command")
                return
            id = toks[1]
            q = toks[2].parse_int().unwrap()
            p = toks[3].parse_int().unwrap()
            if q == 0:
                self.reject(no, "invalid quantity")
                return
            if p == 0:
                self.reject(no, "invalid price")
                return
            if not self.resting.contains(id):
                self.reject(no, f"unknown order {id}")
                return
            i = self.resting.get(id).unwrap()
            if p == self.price[i] and q <= self.qty[i]:
                self.qty[i] = q
                return
            s = self.side[i]
            self.alive[i] = 0
            self.resting.remove(id)
            self.add(s, id, q, p, false)
            return
        self.reject(no, "bad command")

def main() -> int:
    """Read commands from stdin and run the matching engine.

    returns: 1 if any line was rejected, else 0.
    """
    text = read_file("/dev/stdin").unwrap_or("")
    var book = Book()
    var no = 0
    for line in text.split("\n"):
        no += 1
        book.run(no, line)
    book.show()
    print(f"TRADES {book.trades} VOLUME {book.volume} NOTIONAL {book.notional}")
    if book.bad > 0:
        return 1
    return 0
```