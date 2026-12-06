# 06 — Limit order book

Run a matching engine for one instrument: orders arrive one per line, are matched by
price-time priority, and the unmatched part of a limit order rests in the book.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only. At most
  50000 lines.
- Lines are numbered from 1. Tokens are separated by one or more spaces (leading and trailing spaces
  allowed). A line with no token is ignored.
- An **id** is one or more characters from `A-Z a-z 0-9 _` (case-sensitive: `a1` and `A1` differ).
- A **quantity** and a **price** are each one to nine decimal digits (leading zeros allowed: `007`
  is 7). Prices are integers (ticks).

## Commands

| command | meaning |
|---|---|
| `BUY ID QTY PRICE` | limit order to buy QTY at PRICE or lower |
| `SELL ID QTY PRICE` | limit order to sell QTY at PRICE or higher |
| `MARKET BUY ID QTY` | market order to buy QTY at any price |
| `MARKET SELL ID QTY` | market order to sell QTY at any price |
| `CANCEL ID` | remove resting order ID from the book |
| `MODIFY ID QTY PRICE` | change resting order ID (see below) |
| `PRINT` | print the book |

Keywords are uppercase. A line whose tokens do not form one of these commands exactly (unknown
keyword, wrong number of tokens, a token that is not a valid id, quantity or price) is rejected with
`bad command`. Otherwise the checks below are made in this order; the first failing one rejects the
line with the given message, and a rejected line has no effect:

1. A quantity of value 0 → `invalid quantity`.
2. A price of value 0 → `invalid price`.
3. `BUY`, `SELL`, `MARKET`: ID was already used by an earlier accepted `BUY`, `SELL` or `MARKET`
   line (whatever has happened to that order since: resting, filled, cancelled) →
   `duplicate id ID`.
4. `CANCEL`, `MODIFY`: ID is not currently resting in the book → `unknown order ID`.

## Matching

The book holds resting buy orders (**bids**) and resting sell orders (**asks**), each with a price
and a remaining quantity, and a time of entry. An incoming buy order matches against asks: while
it has quantity left and the book has an ask whose price is at most the buy order's limit price
(any price for a market order), it trades with the **best** ask: the lowest-priced one, and among
asks at that price the one that entered the book earliest. The trade quantity is the smaller of the
two remaining quantities and the trade price is always the **resting** order's price. Both
remaining quantities decrease; a resting order whose quantity reaches 0 leaves the book. An
incoming sell order is symmetric: it matches bids whose price is at least its limit price, best
bid first (the highest price, then the earliest).

Orders match whatever their ids. After matching:

- a limit order with quantity left rests in the book at its price, entering at this moment (behind
  every order already resting at that price);
- a market order never rests: if it has quantity left, the line `UNFILLED id=ID qty=Q` is printed
  (Q is the quantity left). This is not a rejection.

`CANCEL ID` removes the order from the book. `MODIFY ID QTY PRICE` on a resting order with remaining
quantity R and price P:

- if PRICE equals P and QTY ≤ R: the remaining quantity becomes QTY and the order keeps its place
  in time priority (QTY = R changes nothing);
- otherwise the order is removed from the book and is then processed exactly as a new limit order
  of the same side and id with quantity QTY and price PRICE (its id does not count as a duplicate): it
  may trade at once, and whatever is left rests with a new time of entry.

An id stays used after its order left the book; a modified order keeps its id.

## Output

- Each trade prints `TRADE buy=BID sell=SID qty=Q price=P` (BID and SID: the ids of the buy and
  the sell order), in the order the trades happen.
- Each rejected line prints `line N: MESSAGE`.
- `PRINT` prints the line `BOOK`, then one line per price level with at least one resting order: all
  ask levels, from the highest price to the lowest, then all bid levels, from the highest price to
  the lowest. A level line is `ASK P` or `BID P` followed, for each order resting at that price in time
  priority order (earliest first), by a space and `ID:R` (R: its remaining quantity).
- All these lines appear in input order. After the last line of input, the book is printed as by
  `PRINT`, followed by the line `TRADES T VOLUME V NOTIONAL X`: T is the number of trades, V the sum
  of their quantities, X the sum of quantity × price over all trades.

Every output line ends with `\n`. In the tests, X fits in a signed 64-bit integer. Exit code: 1 if
any line was rejected, 0 otherwise.

## Examples

### Example 1

Input:
```
SELL s1 10 101
SELL s2 5 100
SELL s3 7 101
BUY b1 3 99
PRINT
BUY b2 12 101
MARKET SELL m1 5
PRINT
```

Output:
```
BOOK
ASK 101 s1:10 s3:7
ASK 100 s2:5
BID 99 b1:3
TRADE buy=b2 sell=s2 qty=5 price=100
TRADE buy=b2 sell=s1 qty=7 price=101
TRADE buy=b1 sell=m1 qty=3 price=99
UNFILLED id=m1 qty=2
BOOK
ASK 101 s1:3 s3:7
BOOK
ASK 101 s1:3 s3:7
TRADES 3 VOLUME 15 NOTIONAL 1504
```

Exit code: 0

### Example 2

Input:
```
BUY a 5 100
BUY b 5 100
BUY c 5 99
MODIFY a 3 100
PRINT
MODIFY a 4 100
SELL x 6 98
BUY a 1 50
CANCEL x
MODIFY z 1 1
MARKET BUY m 4
  SELL   y  0010  0099  
BUY q 0 10
SELL r 5 000
MODIFY c 2 0
BUY big 1 1234567890
buy w 1 1
MARKET SELL a
MARKET BUY m2 1
CANCEL y
CANCEL c
SELL t 2 120
SELL u 1 110
MODIFY t 2 115
```

Output:
```
BOOK
BID 100 a:3 b:5
BID 99 c:5
TRADE buy=b sell=x qty=5 price=100
TRADE buy=a sell=x qty=1 price=100
line 8: duplicate id a
line 9: unknown order x
line 10: unknown order z
UNFILLED id=m qty=4
TRADE buy=a sell=y qty=3 price=100
TRADE buy=c sell=y qty=5 price=99
line 13: invalid quantity
line 14: invalid price
line 15: invalid price
line 16: bad command
line 17: bad command
line 18: bad command
TRADE buy=m2 sell=y qty=1 price=99
line 21: unknown order c
BOOK
ASK 115 t:2
ASK 110 u:1
TRADES 5 VOLUME 15 NOTIONAL 1494
```

Exit code: 1
