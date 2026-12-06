```pat
"""A limit order book matching engine."""

def heap_push(h: var list[int], k: int):
    """Push a key onto a min-heap.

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
    """Remove the smallest key of a non-empty min-heap.

    h: the heap.
    """
    last = h.pop().unwrap()
    n = len(h)
    if n == 0:
        return
    h[0] = last
    var i = 0
    while true:
        l = 2 * i + 1
        if l >= n:
            break
        var m = l
        if l + 1 < n and h[l + 1] < h[l]:
            m = l + 1
        if h[m] < h[i]:
            h.swap(m, i)
            i = m
        else:
            break

class Book:
    """The order book.

    ids: order ids by order index.
    oside: 0 for buy, 1 for sell.
    oprice: limit prices.
    oqty: remaining quantities.
    alive: whether the order rests (or is being processed).
    heaps: per side, a heap of price keys.
    levels: per side, price to queue of order indexes.
    heads: per side, price to first possibly live queue position.
    resting: id to index of resting orders.
    used: ids already used.
    trades: trade count.
    volume: traded quantity.
    notional: sum of quantity times price.
    """
    ids: list[str]
    oside: list[int]
    oprice: list[int]
    oqty: list[int]
    alive: list[bool]
    heaps: list[list[int]]
    levels: list[dict[int, list[int]]]
    heads: list[dict[int, int]]
    resting: dict[str, int]
    used: set[str]
    trades: int
    volume: int
    notional: int

    def new_order(var self, id: str, s: int, qty: int, price: int) -> int:
        """Create an order record.

        id: the id.
        s: the side.
        qty: the quantity.
        price: the price.
        returns: its index.
        """
        self.ids.append(id)
        self.oside.append(s)
        self.oprice.append(price)
        self.oqty.append(qty)
        self.alive.append(false)
        return len(self.ids) - 1

    def best(var self, s: int) -> int:
        """Find the best resting order on a side.

        s: the side.
        returns: its index, or -1.
        """
        while len(self.heaps[s]) > 0:
            key = self.heaps[s][0]
            price = key if s == 1 else -key
            var head = self.heads[s][price]
            n = len(self.levels[s][price])
            while head < n and not self.alive[self.levels[s][price][head]]:
                head += 1
            if head < n:
                self.heads[s][price] = head
                return self.levels[s][price][head]
            heap_pop(self.heaps[s])
            self.levels[s].remove(price)
            self.heads[s].remove(price)
        return -1

    def rest(var self, idx: int):
        """Put an order into the book.

        idx: the order index.
        """
        s = self.oside[idx]
        price = self.oprice[idx]
        myid = self.ids[idx]
        if not (price in self.levels[s]):
            self.levels[s].set(price, [])
            self.heads[s].set(price, 0)
            key = price if s == 1 else -price
            heap_push(self.heaps[s], key)
        self.levels[s][price].append(idx)
        self.alive[idx] = true
        self.resting.set(myid, idx)

    def process(var self, idx: int, limit: bool):
        """Match an incoming order and rest or report the remainder.

        idx: the order index.
        limit: true for a limit order.
        """
        s = self.oside[idx]
        o = 1 - s
        price = self.oprice[idx]
        while self.oqty[idx] > 0:
            b = self.best(o)
            if b < 0:
                break
            bp = self.oprice[b]
            if limit:
                if s == 0 and bp > price:
                    break
                if s == 1 and bp < price:
                    break
            var q = self.oqty[idx]
            if self.oqty[b] < q:
                q = self.oqty[b]
            buyid = self.ids[idx] if s == 0 else self.ids[b]
            sellid = self.ids[b] if s == 0 else self.ids[idx]
            print(f"TRADE buy={buyid} sell={sellid} qty={q} price={bp}")
            self.trades += 1
            self.volume += q
            self.notional += q * bp
            self.oqty[b] -= q
            self.oqty[idx] -= q
            if self.oqty[b] == 0:
                self.alive[b] = false
                bid = self.ids[b]
                self.resting.remove(bid)
        if self.oqty[idx] > 0:
            if limit:
                self.rest(idx)
            else:
                left = self.oqty[idx]
                myid = self.ids[idx]
                print(f"UNFILLED id={myid} qty={left}")

    def kill(var self, idx: int):
        """Remove a resting order.

        idx: the order index.
        """
        self.alive[idx] = false
        myid = self.ids[idx]
        self.resting.remove(myid)

    def print_book(self):
        """Print the book."""
        print("BOOK")
        for s in [1, 0]:
            var keys = self.heaps[s].clone()
            keys.sort()
            label = "ASK" if s == 1 else "BID"
            var order: list[int] = []
            if s == 1:
                for i in range(len(keys) - 1, -1, -1):
                    order.append(keys[i])
            else:
                for i in range(len(keys)):
                    order.append(keys[i])
            for key in order:
                price = key if s == 1 else -key
                var text = ""
                var any = false
                for idx in self.levels[s][price]:
                    if self.alive[idx]:
                        any = true
                        r = self.oqty[idx]
                        nm = self.ids[idx]
                        text += f" {nm}:{r}"
                if any:
                    print(f"{label} {price}{text}")

def is_id(t: str) -> bool:
    """Check an id token.

    t: the token.
    returns: true if valid.
    """
    if len(t) == 0:
        return false
    for c in t:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def is_num(t: str) -> bool:
    """Check a quantity or price token.

    t: the token.
    returns: true if one to nine digits.
    """
    if len(t) == 0 or len(t) > 9:
        return false
    for c in t:
        if c < '0' or c > '9':
            return false
    return true

def parse_num(t: str) -> int:
    """Parse a digit string.

    t: the digits.
    returns: the value.
    """
    var v = 0
    for c in t:
        v = v * 10 + int(c) - 48
    return v

def main() throws IoError:
    """Read commands from stdin and run the engine.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var ids: list[str] = []
    var oside: list[int] = []
    var oprice: list[int] = []
    var oqty: list[int] = []
    var alive: list[bool] = []
    var heaps: list[list[int]] = [[], []]
    var levels: list[dict[int, list[int]]] = [{}, {}]
    var heads: list[dict[int, int]] = [{}, {}]
    var resting: dict[str, int] = {}
    var used: set[str] = set()
    var bk = Book(move ids, move oside, move oprice, move oqty, move alive, move heaps, move levels, move heads, move resting, move used, 0, 0, 0)
    var rejected = false
    for n, line in enumerate(lines, 1):
        t = [w for w in line.split(" ") if w != ""]
        if len(t) == 0:
            continue
        cmd = t[0]
        var kind = 0
        var s = 0
        var id = ""
        var qty = 1
        var price = 1
        var valid = false
        if (cmd == "BUY" or cmd == "SELL") and len(t) == 4:
            if is_id(t[1]) and is_num(t[2]) and is_num(t[3]):
                valid = true
                kind = 1
                s = 0 if cmd == "BUY" else 1
                id = t[1]
                qty = parse_num(t[2])
                price = parse_num(t[3])
        elif cmd == "MARKET" and len(t) == 4:
            if (t[1] == "BUY" or t[1] == "SELL") and is_id(t[2]) and is_num(t[3]):
                valid = true
                kind = 2
                s = 0 if t[1] == "BUY" else 1
                id = t[2]
                qty = parse_num(t[3])
        elif cmd == "CANCEL" and len(t) == 2:
            if is_id(t[1]):
                valid = true
                kind = 3
                id = t[1]
        elif cmd == "MODIFY" and len(t) == 4:
            if is_id(t[1]) and is_num(t[2]) and is_num(t[3]):
                valid = true
                kind = 4
                id = t[1]
                qty = parse_num(t[2])
                price = parse_num(t[3])
        elif cmd == "PRINT" and len(t) == 1:
            valid = true
            kind = 5
        if not valid:
            print(f"line {n}: bad command")
            rejected = true
            continue
        if kind == 5:
            bk.print_book()
            continue
        if kind == 3:
            if not (id in bk.resting):
                print(f"line {n}: unknown order {id}")
                rejected = true
                continue
            cidx = bk.resting[id]
            bk.kill(cidx)
            continue
        if qty == 0:
            print(f"line {n}: invalid quantity")
            rejected = true
            continue
        if kind != 2 and price == 0:
            print(f"line {n}: invalid price")
            rejected = true
            continue
        if kind == 1 or kind == 2:
            if id in bk.used:
                print(f"line {n}: duplicate id {id}")
                rejected = true
                continue
            bk.used.add(id)
            idx = bk.new_order(id, s, qty, price)
            bk.process(idx, kind == 1)
        else:
            if not (id in bk.resting):
                print(f"line {n}: unknown order {id}")
                rejected = true
                continue
            midx = bk.resting[id]
            r = bk.oqty[midx]
            p = bk.oprice[midx]
            if price == p and qty <= r:
                bk.oqty[midx] = qty
            else:
                side = bk.oside[midx]
                bk.kill(midx)
                nidx = bk.new_order(id, side, qty, price)
                bk.process(nidx, true)
    bk.print_book()
    tr = bk.trades
    vo = bk.volume
    no = bk.notional
    print(f"TRADES {tr} VOLUME {vo} NOTIONAL {no}")
    if rejected:
        exit(1)
```