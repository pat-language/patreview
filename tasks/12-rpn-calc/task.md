# 12 — RPN calculator with per-line errors

Evaluate one integer Reverse Polish Notation expression per input line. A line with an
error prints an error message; evaluation continues with the next line.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
Each line is one expression: tokens separated by one or more spaces, possibly with leading
or trailing spaces. Every line, including an empty one, is an expression.

## Tokens

- **Integer**: an optional `-` followed by one or more decimal digits (`7`, `-12`, `007`).
  Pushes its value. (`+5`, `--5`, `1.5` are not integers.)
- **Binary operators** `+ - * / %`: pop `b` (the top), then pop `a`, push `a op b`.
  - `/` is integer division **truncating toward zero**: `7 2 /` → 3, `-7 2 /` → -3, `7 -2 /` → -3.
  - `%` is the remainder matching that division: `a - b * (a / b)`, so it has the sign of `a`:
    `-7 2 %` → -1, `7 -2 %` → 1.
- **`dup`**: push a copy of the top. **`swap`**: exchange the top two. **`drop`**: remove the top.
- Anything else is a bad token.

All values, including intermediate ones, fit in a signed 64-bit integer in the tests.

## Evaluation and output

Tokens are processed left to right on an empty stack. The first error stops the line's
evaluation, and the line's output is that error:

- `error: bad token T` — T is not a valid token (T printed as it appears);
- `error: stack underflow` — an operator needs more values than the stack holds
  (binary operators and `swap` need 2, `dup` and `drop` need 1);
- `error: division by zero` — `/` or `%` with `b = 0`.

If all tokens are processed without error, the stack must hold exactly one value, which is
printed as a decimal integer. Otherwise the output is `error: stack has K items`, where K
is the number of values left (an empty line gives `error: stack has 0 items`).

Exactly one output line per input line, each ending with `\n`. Exit code: 0 if no line
produced an error, 1 otherwise.

## Examples

### Example 1

Input:
```
3 4 + 2 *
  10 3 -  
-7 2 /
-7 2 %
```

Output:
```
14
7
-3
-1
```

Exit code: 0

### Example 2

Input:
```
1 0 /
5 dup *
+
1 2 3
2 x +

4 2 swap -
1 2 + +5
3 drop drop
```

Output:
```
error: division by zero
25
error: stack underflow
error: stack has 3 items
error: bad token x
error: stack has 0 items
-2
error: bad token +5
error: stack underflow
```

Exit code: 1
