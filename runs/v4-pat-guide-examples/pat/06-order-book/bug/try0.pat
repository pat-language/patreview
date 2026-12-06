"""Limit order book: price-time priority matching over commands on stdin."""

class Heap:
    """A binary min-heap of ints.

    data: the heap array.
    """
    data: list[int]

    def size(self) -> int:
        """The number of entries.

        returns: the count.
        """
        return len(self.data)

    def top(self) -> int:
        """The smallest entry.

        returns: the minimum value.
        """
        return self.data[0]

    def push(var self, v: int):
        """Insert a value.

        v: the value.
        """
        self.data.append(v)
        var i = len(self.data) - 1
        while i > 0:
            p = (i - 1) / 2
            if self.data[p] > self.data[i]:
                self.data.swap(p, i)
                i = p
            else:
                break

    def pop(var self):
        """Remove the smallest entry."""
        last = self.data.pop().unwrap()
        n = len(self.data)
        if n == 0:
            return
        self.data[0] = last
        var i = 0
        while true:
            l = 2 * i + 1
            if l >= n:
                break
            var m = l
            if l + 1 < n and self.data[l + 1] < self.data[l]:
                m = l + 1
            if self.data[m] < self.data[i]:
                self.data.swap(m, i)
                i = m
            else:
                break

class Book:
    """The order book and trade totals.

    ids: order ids by index.
    qty: remaining quantities.
    price: limit prices.
    buy: whether the order is a buy.
    alive: whether the order is resting.
    levels: order indexes by level key (price * 2 + side).
    heads: first possibly live position of each level.
    hs: heaps of prices; 0 asks (price), 1 bids (negated price).
    resting: id to order index for resting orders.
    trades: trade count.
    volume: traded quantity.
    notional: sum of quantity times price.
    """
    ids: list[str]
    qty: list[int]
    price: list[int]
    buy: list[bool]
    alive: list[bool]
    levels: dict[int, list[int]]
    heads: dict[int, int]
    hs: list[Heap]
    resting: dict[str, int]
    trades: int
    volume: int
    notional: int

    def best(var self, s: int) -> int:
        """Find the best resting order on a side, cleaning dead levels.

        s: 0 for asks, 1 for bids.
        returns: the order index, or -1.
        """
        while true:
            if self.hs[s].size() == 0:
                return -1
            v = self.hs[s].top()
            p = v if s == 0 else -v
            key = p * 2 + s
            var i = self.heads[key]
            n = len(self.levels[key])
            while i < n and not self.alive[self.levels[key][i]]:
                i += 1
            if i < n:
                self.heads[key] = i
                return self.levels[key][i]
            self.levels.remove(key)
            self.heads.remove(key)
            self.hs[s].pop()
        return -1

    def run(var self, oid: str, is_buy: bool, qty: int, price: int, market: bool):
        """Process an incoming order.

        oid: its id.
        is_buy: the side.
        qty: the quantity.
        price: the limit price (ignored for market).
        market: whether it is a market order.
        """
        var left = qty
        opp = 0 if is_buy else 1
        while left > 0:
            j = self.best(opp)
            if j < 0:
                break
            rp = self.price[j]
            if not market:
                if is_buy and rp > price:
                    break
                if (not is_buy) and rp < price:
                    break
            t = min(left, self.qty[j])
            buyer = oid if is_buy else self.ids[j]
            seller = self.ids[j] if is_buy else oid
            print(f"TRADE buy={buyer} sell={seller} qty={t} price={rp}")
            self.trades += 1
            self.volume += t
            self.notional += t * rp
            left -= t
            self.qty[j] -= t
            if self.qty[j] == 0:
                self.alive[j] = false
                self.resting.remove(self.ids[j])
        if left > 0:
            if market:
                print(f"UNFILLED id={oid} qty={left}")
            else:
                idx = len(self.ids)
                self.ids.append(oid)
                self.qty.append(left)
                self.price.append(price)
                self.buy.append(is_buy)
                self.alive.append(true)
                s = 1 if is_buy else 0
                key = price * 2 + s
                if key not in self.levels:
                    self.levels.set(key, [])
                    self.heads.set(key, 0)
                    self.hs[s].push(-price if is_buy else price)
                self.levels[key].append(idx)
                self.resting.set(oid, idx)

    def cancel(var self, oid: str):
        """Remove a resting order.

        oid: its id.
        """
        idx = self.resting[oid]
        self.alive[idx] = false
        self.resting.remove(oid)

    def modify(var self, oid: str, qty: int, price: int):
        """Modify a resting order.

        oid: its id.
        qty: the new quantity.
        price: the new price.
        """
        j = self.resting[oid]
        self.qty[j] = qty
        if price == self.price[j] and qty <= self.qty[j]:
            self.qty[j] = qty
            return
        b = self.buy[j]
        self.alive[j] = false
        self.resting.remove(oid)
        self.run(oid, b, qty, price, false)

    def print_book(self):
        """Print the book."""
        var asks: list[(int, str)] = []
        var bids: list[(int, str)] = []
        for key in self.levels.keys():
            s = key % 2
            p = key / 2
            var text = ""
            var any_live = false
            for k in range(self.heads[key], len(self.levels[key])):
                idx = self.levels[key][k]
                if self.alive[idx]:
                    any_live = true
                    text += f" {self.ids[idx]}:{self.qty[idx]}"
            if any_live:
                if s == 0:
                    asks.append((p, f"ASK {p}{text}"))
                else:
                    bids.append((p, f"BID {p}{text}"))
        print("BOOK")
        for t in sorted(asks, key = lambda t: -t[0]):
            print(t[1])
        for t in sorted(bids, key = lambda t: -t[0]):
            print(t[1])

def is_id(s: str) -> bool:
    """Whether a token is a valid id.

    s: the token.
    returns: true when valid.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def parse_num(s: str) -> int:
    """Parse a one-to-nine digit number.

    s: the token.
    returns: the value, or -1 when invalid.
    """
    if len(s) == 0 or len(s) > 9:
        return -1
    var v = 0
    for c in s:
        if c < '0' or c > '9':
            return -1
        v = v * 10 + (int(c) - 48)
    return v

def main() throws IoError:
    """Run the matching engine over stdin.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var book = Book([], [], [], [], [], {}, {}, [Heap([]), Heap([])], {}, 0, 0, 0)
    var used: set[str] = set()
    var rejected = false
    for ln, line in enumerate(lines, 1):
        toks = [w for w in line.split(" ") if w != ""]
        n = len(toks)
        if n == 0:
            continue
        cmd = toks[0]
        var kind = "bad"
        var oid = ""
        var qty = 0
        var price = 0
        var is_buy = false
        if cmd == "BUY" or cmd == "SELL":
            if n == 4 and is_id(toks[1]) and parse_num(toks[2]) >= 0 and parse_num(toks[3]) >= 0:
                kind = "LIMIT"
                is_buy = cmd == "BUY"
                oid = toks[1]
                qty = parse_num(toks[2])
                price = parse_num(toks[3])
        elif cmd == "MARKET":
            if n == 4 and (toks[1] == "BUY" or toks[1] == "SELL") and is_id(toks[2]) and parse_num(toks[3]) >= 0:
                kind = "MARKET"
                is_buy = toks[1] == "BUY"
                oid = toks[2]
                qty = parse_num(toks[3])
        elif cmd == "CANCEL":
            if n == 2 and is_id(toks[1]):
                kind = "CANCEL"
                oid = toks[1]
        elif cmd == "MODIFY":
            if n == 4 and is_id(toks[1]) and parse_num(toks[2]) >= 0 and parse_num(toks[3]) >= 0:
                kind = "MODIFY"
                oid = toks[1]
                qty = parse_num(toks[2])
                price = parse_num(toks[3])
        elif cmd == "PRINT":
            if n == 1:
                kind = "PRINT"
        var msg = ""
        if kind == "bad":
            msg = "bad command"
        elif kind == "PRINT":
            book.print_book()
            continue
        elif kind == "CANCEL":
            if oid not in book.resting:
                msg = f"unknown order {oid}"
        else:
            if qty == 0:
                msg = "invalid quantity"
            elif kind != "MARKET" and price == 0:
                msg = "invalid price"
            elif kind == "LIMIT" or kind == "MARKET":
                if oid in used:
                    msg = f"duplicate id {oid}"
            else:
                if oid not in book.resting:
                    msg = f"unknown order {oid}"
        if msg != "":
            print(f"line {ln}: {msg}")
            rejected = true
            continue
        if kind == "CANCEL":
            book.cancel(oid)
        elif kind == "MODIFY":
            book.modify(oid, qty, price)
        else:
            used.add(oid)
            book.run(oid, is_buy, qty, price, kind == "MARKET")
    book.print_book()
    print(f"TRADES {book.trades} VOLUME {book.volume} NOTIONAL {book.notional}")
    if rejected:
        exit(1)
