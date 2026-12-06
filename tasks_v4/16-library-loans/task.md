# 16 — Library loans

Run a small library: books with several copies, members who borrow, return, renew and
reserve them, late fees, and copies set aside for the members who reserved them.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
- Lines are numbered from 1. Tokens are separated by one or more spaces; leading and
  trailing spaces are allowed. A line with no token is ignored.
- Every other line is a command; its second token is always DAY, the day on which it
  happens.

Token kinds:

- DAY: 1 to 9 decimal digits (leading zeros allowed), a value ≥ 0.
- MEMBER: one or more characters from `a-z`.
- BOOK: one or more characters from `A-Z 0-9 -`.
- COPIES and LIMIT: 1 to 9 decimal digits (leading zeros allowed), a value ≥ 1.
- AMOUNT: 1 to 7 decimal digits, a `.`, exactly 2 decimal digits (`3.50`, `0.25`,
  `007.00`), a value greater than zero; it is an amount of money in cents (`3.50` is 350
  cents).

| command | |
|---|---|
| `addbook DAY BOOK COPIES` | add COPIES copies of BOOK (a new book or more copies of a known one) |
| `join DAY MEMBER` or `join DAY MEMBER LIMIT` | a new member who may hold at most LIMIT loans at once (3 when omitted) |
| `borrow DAY MEMBER BOOK` | borrow a copy |
| `return DAY MEMBER BOOK` | return the borrowed copy |
| `reserve DAY MEMBER BOOK` | join the book's hold queue |
| `renew DAY MEMBER BOOK` | extend a loan |
| `pay DAY MEMBER AMOUNT` | pay late fees |
| `report DAY` | print the state of the library |

A line whose first token is not one of these eight words, or with the wrong number of
tokens, or with a token not of its kind, is **malformed**.

## Rules

- A loan made on day D is **due** on day D + 14. A loan is **overdue** on a day later than
  its due day.
- Returning a loan on day R > due costs a late fee of 25 cents per day of delay
  (R − due days), capped at 500 cents for that loan; the fee is added to the member's
  **balance owed** (initially 0). Returning on or before the due day costs nothing.
- A member whose balance owed is 300 cents or more is **blocked**.
- Each copy of a book is in exactly one place: on the **shelf**, **on loan** to a
  member, or **set aside** for a member.
- Each book has a **hold queue** of members, in order of reservation.
- **Freeing a copy on day S** (a return on day S, `addbook` on day S — once per added
  copy — or an expiry, below): if the book's hold queue is empty, the copy goes to the
  shelf. Otherwise the first member of the queue leaves the queue and the copy is set
  aside for them **until day S + 3**; output `hold BOOK for MEMBER until S+3` (the number).
- A set-aside copy can be borrowed only by its member, on any day up to and including
  its "until" day. A set-aside copy whose "until" day is U **expires** before the first
  command with a day later than U, as explained below.

## Processing a line

1. Malformed → rejected with `bad command`.
2. Otherwise, if DAY is smaller than the **current day** → rejected with
   `day out of order`. The current day starts at 0 and becomes DAY each time a line
   passes this check (also when the command is then refused at step 4).
3. **Expiries**: while some set-aside copy has an "until" day U < DAY, take the one with
   the smallest U (equal U: smallest BOOK, then smallest MEMBER, in ASCII order), output
   `expired BOOK for MEMBER`, remove that member's set-aside, and free the copy on day
   U + 1 (it may go to the next member of the queue, whose new set-aside may itself
   expire in this same loop).
4. Run the command: its checks are made in the order listed, the first failing one
   refuses it with the message given, and a refused command changes nothing.

Every rejected or refused line outputs `line N: <message>`. A successful command outputs
its line, then the `hold` lines it causes, if any.

### Commands

**addbook**: never refused. Output `added BOOK copies T`, T being the book's new total
number of copies, then free each added copy on DAY.

**join**: MEMBER already joined → `member exists MEMBER`. Output `joined MEMBER limit L`.

**borrow**:
1. unknown member → `unknown member MEMBER`;
2. unknown book → `unknown book BOOK`;
3. the member already has a loan of this book → `already borrowed`;
4. the member is blocked → `fees owed X` (X: the balance owed);
5. one of the member's loans is overdue on DAY → `overdue loan`;
6. the member already has LIMIT loans → `limit reached`;
7. if a copy of this book is set aside for this member, the member borrows it; otherwise,
   if a copy is on the shelf, the member borrows it; otherwise → `unavailable`.

Output `borrowed MEMBER BOOK due D` (D = DAY + 14).

**return**: unknown member; unknown book (messages as above); the member has no loan of
this book → `not borrowed`. Output `returned MEMBER BOOK`, followed by ` fee X` when the
late fee is not zero; then free the copy on DAY.

**renew**: unknown member; unknown book; `not borrowed`; the member is blocked →
`fees owed X`; this loan is overdue on DAY → `overdue loan`; the loan was already renewed
twice → `renewal limit`; the book's hold queue is not empty → `holds pending`. The loan
becomes due on DAY + 14; output `renewed MEMBER BOOK due D`.

**reserve**: unknown member; unknown book; the member is blocked → `fees owed X`; the
member has a loan of this book → `already borrowed`; the member is in this book's hold
queue or has a copy of it set aside → `already reserved`; a copy is on the shelf →
`available`. The member joins the end of the queue; output
`reserved MEMBER BOOK position P` (P: their position in the queue, from 1).

**pay**: unknown member; AMOUNT greater than the balance owed → `exceeds balance X`.
Output `paid MEMBER A balance X` (A: the amount, X: the new balance owed).

**report**: never refused. Output `report day DAY`, then for each member in ASCII order
of name: `member MEMBER owes X loans N`, followed by one line
`loan MEMBER BOOK due D renewals R` per loan of that member, in ASCII order of BOOK;
then for each book in ASCII order: `book BOOK total T shelf S loaned L aside A queue Q`
(the numbers of copies in each place and the length of the hold queue). In a `loan` line,
D is the loan's current due day and R the number of times it was renewed.

## Output

The lines above, in order. Numbers (days included, such as DAY in `report day DAY`) are
printed in decimal without leading zeros. Money is printed in units with exactly two
digits after the point and no leading zeros in the integer part (`0.00`, `0.25`,
`12.50`). Every output line ends with `\n`. Exit code: 1 if at least one line was rejected or refused,
0 otherwise.

## Examples

### Example 1

Input:
```
addbook 1 B-1 1
addbook 1 X9 2
join 1 ann
join 2 bob 1
borrow 2 ann B-1
reserve 3 bob B-1
borrow 3 bob X9
return 20 ann B-1
return 21 bob X9
borrow 22 bob B-1
borrow 22 ann X9
renew 30 ann X9
pay 31 ann 1.00
report 31
```

Output:
```
added B-1 copies 1
added X9 copies 2
joined ann limit 3
joined bob limit 1
borrowed ann B-1 due 16
reserved bob B-1 position 1
borrowed bob X9 due 17
returned ann B-1 fee 1.00
hold B-1 for bob until 23
returned bob X9 fee 1.00
borrowed bob B-1 due 36
borrowed ann X9 due 36
renewed ann X9 due 44
paid ann 1.00 balance 0.00
report day 31
member ann owes 0.00 loans 1
loan ann X9 due 44 renewals 1
member bob owes 1.00 loans 1
loan bob B-1 due 36 renewals 0
book B-1 total 1 shelf 0 loaned 1 aside 0 queue 0
book X9 total 2 shelf 1 loaned 1 aside 0 queue 0
```

Exit code: 0

### Example 2

Input:
```
addbook 0 B 1
join 0 cy 1
join 0 dee
join 0 eve
borrow 1 cy B
borrow 1 dee B
reserve 1 dee B
reserve 2 eve B
reserve 2 eve B
renew 10 cy B
return 40 cy B
borrow 41 cy B
report 50
pay 50 cy 6.00
pay 50 cy 2.50
borrow 49 cy B
borrow 50 cy B
reserve 50 eve B
renew 51 cy B
borrow 52 zed B
borrow 52 eve B2
Return 52 cy B
renew 60 cy B
return 66 cy B
reserve 66 dee B
addbook 67 B 2
borrow 68 cy B
pay 68 cy 0.01
borrow 68 cy B
borrow 68 cy B
addbook 68 C 1
borrow 68 cy C
borrow 69 eve B
reserve 70 dee B
return 70 dee B
renew 80 eve B
renew 83 eve B
renew  0083  eve  B
borrow 98 eve C
```

Output:
```
added B copies 1
joined cy limit 1
joined dee limit 3
joined eve limit 3
borrowed cy B due 15
line 6: unavailable
reserved dee B position 1
reserved eve B position 2
line 9: already reserved
line 10: holds pending
returned cy B fee 5.00
hold B for dee until 43
line 12: fees owed 5.00
expired B for dee
hold B for eve until 47
expired B for eve
report day 50
member cy owes 5.00 loans 0
member dee owes 0.00 loans 0
member eve owes 0.00 loans 0
book B total 1 shelf 1 loaned 0 aside 0 queue 0
line 14: exceeds balance 5.00
paid cy 2.50 balance 2.50
line 16: day out of order
borrowed cy B due 64
reserved eve B position 1
line 19: holds pending
line 20: unknown member zed
line 21: unknown book B2
line 22: bad command
line 23: holds pending
returned cy B fee 0.50
hold B for eve until 69
reserved dee B position 1
added B copies 3
hold B for dee until 70
line 27: fees owed 3.00
paid cy 0.01 balance 2.99
borrowed cy B due 82
line 30: already borrowed
added C copies 1
line 32: limit reached
borrowed eve B due 83
line 34: already reserved
line 35: not borrowed
expired B for dee
renewed eve B due 94
renewed eve B due 97
line 38: renewal limit
line 39: overdue loan
```

Exit code: 1
