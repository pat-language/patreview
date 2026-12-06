import sys, re, heapq

ID = re.compile(r'[A-Za-z0-9_]+\Z')
NUM = re.compile(r'[0-9]{1,9}\Z')


class O:
    __slots__ = ('id', 'side', 'price', 'qty', 'seq', 'alive')


def main():
    data = sys.stdin.read().split('\n')
    out = []
    bids = []
    asks = []
    resting = {}
    used = set()
    seq = 0
    stats = [0, 0, 0]
    rejected = False

    def match(side, oid, qty, limit):
        # returns remaining qty
        if side == 'BUY':
            h = asks
        else:
            h = bids
        while qty > 0 and h:
            key, s, o = h[0]
            if not o.alive or o.seq != s:
                heapq.heappop(h)
                continue
            if limit is not None:
                if side == 'BUY' and o.price > limit:
                    break
                if side == 'SELL' and o.price < limit:
                    break
            q = min(qty, o.qty)
            if side == 'BUY':
                out.append("TRADE buy=%s sell=%s qty=%d price=%d" % (oid, o.id, q, o.price))
            else:
                out.append("TRADE buy=%s sell=%s qty=%d price=%d" % (o.id, oid, q, o.price))
            stats[0] += 1
            stats[1] += q
            stats[2] += q * o.price
            qty -= q
            o.qty -= q
            if o.qty == 0:
                o.alive = False
                del resting[o.id]
                heapq.heappop(h)
        return qty

    def rest(side, oid, qty, price):
        nonlocal seq
        seq += 1
        o = O()
        o.id = oid
        o.side = side
        o.price = price
        o.qty = qty
        o.seq = seq
        o.alive = True
        resting[oid] = o
        if side == 'BUY':
            heapq.heappush(bids, (-price, seq, o))
        else:
            heapq.heappush(asks, (price, seq, o))

    def book():
        out.append("BOOK")
        for side in ('SELL', 'BUY'):
            lv = {}
            for o in resting.values():
                if o.side == side:
                    lv.setdefault(o.price, []).append(o)
            for p in sorted(lv, reverse=True):
                L = sorted(lv[p], key=lambda x: x.seq)
                out.append("%s %d%s" % ("ASK" if side == 'SELL' else "BID", p,
                                        "".join(" %s:%d" % (x.id, x.qty) for x in L)))

    for n, line in enumerate(data, 1):
        t = [x for x in line.split(' ') if x]
        if not t:
            continue
        k = t[0]
        cmd = None
        if k in ('BUY', 'SELL') and len(t) == 4 and ID.match(t[1]) and NUM.match(t[2]) and NUM.match(t[3]):
            cmd = ('L', k, t[1], int(t[2]), int(t[3]))
        elif k == 'MARKET' and len(t) == 4 and t[1] in ('BUY', 'SELL') and ID.match(t[2]) and NUM.match(t[3]):
            cmd = ('M', t[1], t[2], int(t[3]), None)
        elif k == 'CANCEL' and len(t) == 2 and ID.match(t[1]):
            cmd = ('C', None, t[1], None, None)
        elif k == 'MODIFY' and len(t) == 4 and ID.match(t[1]) and NUM.match(t[2]) and NUM.match(t[3]):
            cmd = ('D', None, t[1], int(t[2]), int(t[3]))
        elif k == 'PRINT' and len(t) == 1:
            book()
            continue
        if cmd is None:
            out.append("line %d: bad command" % n)
            rejected = True
            continue
        kind, side, oid, qty, price = cmd
        err = None
        if kind != 'C':
            if qty == 0:
                err = "invalid quantity"
            elif price is not None and price == 0:
                err = "invalid price"
                used.add(oid)
        if err is None:
            if kind in ('L', 'M'):
                if oid in used:
                    err = "duplicate id " + oid
            else:
                if oid not in resting:
                    err = "unknown order " + oid
        if err:
            out.append("line %d: %s" % (n, err))
            rejected = True
            continue
        if kind == 'L':
            used.add(oid)
            r = match(side, oid, qty, price)
            if r > 0:
                rest(side, oid, r, price)
        elif kind == 'M':
            used.add(oid)
            r = match(side, oid, qty, None)
            if r > 0:
                out.append("UNFILLED id=%s qty=%d" % (oid, r))
        elif kind == 'C':
            o = resting.pop(oid)
            o.alive = False
        else:
            o = resting[oid]
            if price == o.price and qty <= o.qty:
                o.qty = qty
            else:
                o.alive = False
                del resting[oid]
                r = match(o.side, oid, qty, price)
                if r > 0:
                    rest(o.side, oid, r, price)
    book()
    out.append("TRADES %d VOLUME %d NOTIONAL %d" % tuple(stats))
    sys.stdout.write("\n".join(out) + "\n")
    sys.exit(1 if rejected else 0)


main()
