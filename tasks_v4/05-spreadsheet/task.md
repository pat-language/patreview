# 05 — Spreadsheet with formulas

Maintain a spreadsheet whose cells hold integer formulas, print cell values on request, then
print every non-empty cell.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only. At most
  3000 lines.
- Lines are numbered from 1. A line containing only spaces (or nothing) is ignored.
- A **cell name** is one uppercase letter `A`-`Z` (the column) followed by a row number from 1 to
  99 written without leading zeros: `A1`, `Z99`, `C10`. (`A0`, `A01`, `A100`, `AA1`, `a1` are not
  cell names.)

## Commands

| line | effect |
|---|---|
| `CELL = FORMULA` | the cell now holds the formula (replacing any previous one) |
| `clear CELL` | the cell becomes empty (no effect if it already is) |
| `print CELL` | prints the cell's current value |

- A line is a **set** line when it consists of: zero or more spaces, a cell name, zero or more
  spaces, `=`, then the formula text, which is everything after that first `=` up to the end of
  the line (possibly nothing). A set line is never rejected: a formula text that is not a valid
  formula still goes into the cell, whose value is then an error (see below).
- Otherwise the line's tokens are separated by one or more spaces (leading and trailing spaces
  allowed). A line that is exactly the two tokens `clear CELL` or `print CELL` (lowercase word, then
  a cell name) is that command. Any other line is rejected with `bad command`.

Every cell is empty at the start; a cell is non-empty from the moment it is set until it is cleared.

## Formulas

The formula text is split into tokens; spaces between tokens are ignored:

- a **number**: a digit `0`-`9` and all the digits that immediately follow it (leading zeros allowed:
  `007` is 7);
- a **word**: a letter and all the letters and digits that immediately follow it (`A1`, `SUM`, `foo`,
  `a1`; `2A1` is the number `2` then the word `A1`);
- one of the characters `+ - * / ( ) , :`.

Any other character makes the formula unparsable (see below). The grammar (left-associative binary operators;
unary minus binds tightest, then `*` `/`, then `+` `-`):

```
formula := expr
expr    := term   { ("+" | "-") term }
term    := unary  { ("*" | "/") unary }
unary   := "-" unary | primary
primary := number | ref | func "(" arg { "," arg } ")" | "(" expr ")"
arg     := ref ":" ref | expr
```

- A word that is followed by the token `(` is a **func**; it must be exactly `SUM`, `MIN`, `MAX` or
  `COUNT`.
- Any other word is a **ref**; it must consist of one or more uppercase letters followed by one or
  more digits (`A1`, `AA1`, `A100`, `A01`). A ref that is not a cell name is an **invalid
  reference**.
- `ref ":" ref` is a **range**: all cells of the rectangle with those two corners (the corners may
  be given in any order: `B3:A1` is the same as `A1:B3`). Ranges exist only as function arguments.

A formula text that does not match the grammar as a whole (including an empty text, an unknown
function name, a word that is neither a func nor a ref, or any extra token) is **unparsable**.

## Values

The value of a non-empty cell is an integer or one of the errors `#PARSE`, `#REF`, `#CYCLE`,
`#DIV0`. It is determined by the first rule that applies:

1. The formula is unparsable → `#PARSE`.
2. The formula contains an invalid reference (anywhere, in a ref or a range corner) → `#REF`.
3. The cell is **cyclic** → `#CYCLE`. The **dependencies** of a cell whose formula passed rules 1
   and 2 are every cell named by a ref in its formula and every cell of every range in it (empty
   cells included); cells stopped by rule 1 or 2, and empty cells, have no dependencies. A cell is
   cyclic when, following dependencies (one or more steps), one can reach a cell that lies on a
   cycle (that is, a cell from which, following dependencies, one gets back to that same cell);
   a cell on a cycle is itself cyclic (`A1 = A1` is cyclic, as is `A1 = SUM(A1:A2)`). This is decided
   from the dependencies alone, whatever other errors the formula might meet.
4. Otherwise the formula is evaluated:
   - a number is its value; a ref to an empty cell is 0, to a non-empty cell is that cell's value
     (possibly an error);
   - `-x` is the negation; `+ - *` as usual; `a / b` is integer division **truncating toward
     zero** (`7/2` → 3, `-7/2` → -3, `7/-2` → -3); `a / 0` is `#DIV0`;
   - a function call collects **items**: its arguments from left to right, where an expression
     argument is one item, and a range contributes the values of its *non-empty* cells, row by row
     from the top row, each row from left to right. `SUM` is the sum of the items (0 if none),
     `MIN` and `MAX` their minimum and maximum (0 if none), `COUNT` their number.

   **Errors propagate.** For a binary operator: if the left operand's value is an error, that is the
   result; otherwise if the right operand's value is an error, that is the result (so `#DIV0` arises
   only when both operands are integers). Negation of an error is that error. A function call whose
   items include errors has the value of the first error item in the order above.

In the tests every number and every integer value, including intermediate ones (every operator
result, every partial sum in any order), fits in a signed 64-bit integer, and no chain of
dependencies between cells that are not cyclic is longer than 40 cells.

## Output

- For each rejected line: `line N: bad command`.
- For each `print CELL`: `CELL VALUE`, the cell's value at that moment, as a decimal integer or the
  error name; for an empty cell, `CELL empty`.
- These lines appear in input order. After the last line of input, a line `---`, then one line
  `CELL VALUE` for every non-empty cell, in row order (row 1 first), and within a row in column order
  (`A` first).

Every output line ends with `\n`. Exit code: 1 if any line was rejected, 0 otherwise.

## Examples

### Example 1

Input:
```
A1 = 10
A2 = A1 * 3 - -4
B1=SUM(A1:A3, 5) / 2
print B1
A3 = 7 / -2
print B1
C1 = MAX(A3, MIN(D1:D9)) + COUNT(B9:A1)
print D5
```

Output:
```
B1 24
B1 23
D5 empty
---
A1 10
B1 23
C1 4
A2 34
A3 -3
```

Exit code: 0

### Example 2

Input:
```
A1 = B1 + 1
B1 = A1
C1 = 1 / 0 + A1
print C1
D1 = C2 + 3
C2 = 2 +
E1 = A100 + 2 +
E2 = A100 + 2
A2 = SUM(E2, D1, 4 / 0)
B2 = MIN(E3:E4) * (2 - 2)
E4 = 1 / 0
print E3
erase A1
print A01
  clear   B1
F1 = SUM(F1:F2)
F2 = AVG(A1)
F3 = -F2 / 0
G1 = F1 + F3
print C1
D2 = COUNT(A1:B1, 7, A1)
print D2
```

Output:
```
C1 #CYCLE
E3 empty
line 13: bad command
line 14: bad command
C1 #DIV0
D2 3
---
A1 1
C1 #DIV0
D1 #PARSE
E1 #PARSE
F1 #CYCLE
G1 #CYCLE
A2 #REF
B2 #DIV0
C2 #PARSE
D2 3
E2 #REF
F2 #PARSE
F3 #PARSE
E4 #DIV0
```

Exit code: 1
