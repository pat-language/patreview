# 12 — Queries on a CSV table

Read a CSV table, then run a list of SQL-like queries on it and print each result.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only. At most 5000
lines. Lines are numbered from 1.

- **Line 1 is the header**: column names separated by `,` (no spaces, no quoting). A column name
  matches `[A-Za-z_][A-Za-z0-9_]*`, is not a keyword (see below; compared case-insensitively:
  `count`, `Sum` are keywords), and the names are distinct (case-sensitive: `a` and `A` differ).
  Otherwise, or if the input is empty, the output is `error: line 1: bad header`.
- The **separator** is the first line after line 1 that is exactly `---`. If there is none, the output
  is `error: missing separator`.
- The lines strictly between the header and the separator are the **rows**. Each row is fields
  separated by `,`, as many fields as the header has names. A field is either
  - **unquoted**: zero or more characters other than `,` and `"`; its value is the text as is
    (spaces included);
  - **quoted**: it starts with `"`; the characters after it are read from left to right: two
    consecutive `"` stand for one `"` in the value, a `"` not followed by another `"` closes the field,
    any other character (commas included) stands for itself. A line that ends before the closing
    `"` is malformed.

  Each field ends at a `,` or at the end of the line (so a quoted field is followed by `,` or the end
  of the line). An empty line is a row of one empty field. A row that does not have this form, or has
  the wrong number of fields, gives the output `error: line N: bad row` for the first such line N.
- The lines after the separator are **queries**, one per line. A line containing only spaces (or
  nothing) is skipped and produces no output.

These three errors are checked in this order (header, separator, rows); on one of them, that line is
the whole output, no query runs, and the exit code is 2.

**Column types.** A column is **integer** if every one of its values (quoted or not) matches `-?[0-9]+`
(so a table without rows has only integer columns); its values are then those integers (`007` is 7,
`-0` is 0). Otherwise the column is **text**. Text values compare by ASCII code, character by
character (a proper prefix is smaller). In the tests, for every integer column, 1000 times the sum of
the absolute values of all its values fits in a signed 64-bit integer, and so does every integer
literal in a query.

## Queries

A query is split into tokens from left to right; spaces separate tokens and are otherwise ignored:

- a **word**: `[A-Za-z_][A-Za-z0-9_]*`. The **keywords**, case-insensitive, are `SELECT WHERE GROUP BY
  ORDER ASC DESC LIMIT AND OR NOT COUNT SUM MIN MAX AVG`; any other word is a **column** name
  (case-sensitive);
- an **integer**: `-?[0-9]+`, an optional `-` immediately followed by digits;
- a **string**: `'`, characters where `''` stands for one `'`, then a closing `'`;
- a symbol: `<=`, `>=`, `!=` (two characters each), or one of `= < > ( ) , *`.

At each position the longest of these matches is taken. If no token starts at some position, the
query's result is `error: unexpected character C` (C: the character there); a `'` that is never
closed gives `error: unterminated string`. Tokenizing is done for the whole query first, so the first
such problem from the left is reported, before any syntax error.

Grammar (`[x]` optional, `{x}` zero or more times, keywords shown uppercase):

```
query      := SELECT item {"," item} [WHERE cond] [GROUP BY column]
              [ORDER BY key {"," key}] [LIMIT count]
item       := column | COUNT "(" "*" ")" | (SUM | MIN | MAX | AVG) "(" column ")"
key        := item [ASC | DESC]
cond       := conj {OR conj}
conj       := neg {AND neg}
neg        := NOT neg | "(" cond ")" | operand compare operand
operand    := column | integer | string
compare    := "=" | "!=" | "<" | "<=" | ">" | ">="
count      := integer without a "-"
```

If the tokens do not form a query, the result is `error: syntax error at T`, where T is the first
token at which the token sequence stops being the beginning of some valid query, written as it
appears in the query (`end` if the query ends too early).

A query is **aggregated** if it has `GROUP BY` or an aggregate (`COUNT SUM MIN MAX AVG`) among its
items or keys. Each token of a syntactically valid query may carry one of these problems:

- a column token naming no column of the table → `error: unknown column X`;
- `SUM` or `AVG` (the function's token) applied to a text column → `error: cannot SUM text column X`
  (or `AVG`);
- a compare token whose two operands both have a type (a literal has its own type; an unknown
  column has none) and the types differ → `error: cannot compare A and B`, where A and B are
  `integer` or `text`, the left operand's type first;
- in an aggregated query, a column token used directly as an item or a key (not inside an
  aggregate), naming a column of the table that is not the `GROUP BY` column (or any column, when
  there is no `GROUP BY`) → `error: column X is not grouped`.

If any token has a problem, the result is the problem of the leftmost such token.

## Evaluation

1. **Filter**: the rows for which the condition holds, in input order (all rows without `WHERE`).
   Comparisons compare integers numerically and texts as above; `NOT`, `AND`, `OR` as usual.
2. **Result rows**: if the query is not aggregated, one result row per filtered row. If it has
   `GROUP BY c`, one result row per distinct value of c among the filtered rows, in the order of
   each value's first appearance; an aggregate is computed over that group's rows. If it is
   aggregated without `GROUP BY`, exactly one result row, over all the filtered rows (possibly none).
   `COUNT(*)` is the number of rows; `SUM` their sum (0 for no row); `MIN` and `MAX` the smallest and
   largest value (by the column's order); `AVG` the exact average; `MIN`, `MAX`, `AVG` of no row are
   `NULL` (this only happens in the single result row, so it is never compared).
   A column item or key has the value of that column in the result row's filtered row (with
   `GROUP BY`, the group's value of the `GROUP BY` column).
3. **Order**: sort the result rows by the keys, the first key first; a key compares the values of its
   item (an `AVG` by its exact value), ascending unless `DESC`. Rows equal on every key keep their
   order from step 2. Without `ORDER BY`, the order of step 2.
4. **Limit**: keep only the first `count` result rows.

## Output

The result of a query is either its error line, or a table: a header line with the items' names
joined by `,` (a column's name; an aggregate as the uppercase function name, `(`, the column name or
`*`, `)`: `COUNT(*)`, `SUM(qty)`), then one line per result row, its items' values joined by `,`.
Integers are printed in decimal without leading zeros; texts as they are (no quoting); `NULL` as
`NULL`; an `AVG` with exactly two digits after the point, rounded to the nearest hundredth, halves
away from zero, computed exactly (`2.50`, `-0.33`, `0.67`), with a `-` only if the printed digits are
not all zero.

The results of the queries are printed in order, separated by one empty line. Every output line ends
with `\n`. Exit code: 2 for a header, separator or row error; otherwise 1 if any query's result is an
error, 0 if none is.

## Examples

### Example 1

Input:
```
name,city,qty,price
apple,Paris,10,3
pear,"Lyon, FR",4,-5
plum,Paris,7,2
fig,Nice,10,8
kiwi,"say ""hi""",1,4
---
SELECT name, qty WHERE qty >= 7 AND NOT city = 'Nice' ORDER BY qty DESC, name
select city, COUNT(*), sum(qty), Avg(price) group by city order by count(*) desc
SELECT MIN(name), MAX(qty), AVG(price) WHERE price < 0 OR (qty > 5 AND city != 'Paris')
SELECT name ORDER BY price LIMIT 2
SELECT AVG(price), AVG(qty) WHERE qty < 10 AND price != 4 OR name = 'kiwi'
```

Output:
```
name,qty
apple,10
plum,7

city,COUNT(*),SUM(qty),AVG(price)
Paris,2,17,2.50
Lyon, FR,1,4,-5.00
Nice,1,10,8.00
say "hi",1,1,4.00

MIN(name),MAX(qty),AVG(price)
fig,10,1.50

name
pear
plum

AVG(price),AVG(qty)
0.33,4.00
```

Exit code: 0

### Example 2

Input:
```
id,tag,score
1,a,5
2,b,
3,a,-2
---
SELECT id, AVG(id) WHERE id > 5
SELECT tag, SUM(score), zz GROUP BY tag
SELECT tag WHERE score = 'x' OR id < 'y'
SELECT tag ORDER BY id LIMIT -1
SELECT id WHERE (id = 1 OR tag = 'a' ORDER BY id
SELECT id, tag WHERE tag <> 'a'
   
SELECT COUNT(*), MAX(tag), AVG(id), MIN(score) WHERE id > 99
SELECT tag WHERE tag = 'it''s' ! 
SELECT AVG(id), MIN(score) WHERE tag = 'a' OR id = 2
SELECT tag, COUNT(*) GROUP BY tag ORDER BY COUNT(*) LIMIT 0
```

Output:
```
error: column id is not grouped

error: cannot SUM text column score

error: cannot compare integer and text

error: syntax error at -1

error: syntax error at ORDER

error: syntax error at >

COUNT(*),MAX(tag),AVG(id),MIN(score)
0,NULL,NULL,NULL

error: unexpected character !

AVG(id),MIN(score)
2.00,

tag,COUNT(*)
```

Exit code: 1
