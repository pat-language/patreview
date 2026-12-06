# 03 — Expression parser with error columns

Parse and evaluate one integer expression per line. Each line prints its fully
parenthesized form and its value, or an error. A line may also assign a variable for the
following lines.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
Columns are numbered from 1 (the first character of a line is column 1). A line that is
empty or contains only spaces is ignored and produces no output.

## Tokens

A line is read from left to right as a sequence of tokens; spaces separate tokens and are
otherwise ignored. At each position, the token is the longest one that starts there:

- **integer**: one or more decimal digits (`7`, `007`);
- **name**: a letter (`A-Z`, `a-z`) or `_`, followed by zero or more letters, digits or `_` (`x`, `area_2`);
- **operator**: one of the single characters `+ - * / % ^ ( ) =`.

So `12ab` is the integer `12` followed by the name `ab`. Any other character (a tab
included) is not part of any token.

## Grammar

A **valid line** is a sequence of tokens matching `line` below (`{ ... }` means zero or more
repetitions, `[ ... ]` means optional, quoted characters are operator tokens):

```
line    = [ name "=" ] expr
expr    = term { ( "+" | "-" ) term }
term    = factor { ( "*" | "/" | "%" ) factor }
factor  = "-" factor | power
power   = atom [ "^" factor ]
atom    = integer | name | "(" expr ")"
```

Hence `+ - * / %` are left-associative, `* / %` bind tighter than `+ -`, unary minus binds
looser than `^`, and `^` is right-associative: `-2^2` is `-(2^2)`, `2^3^2` is `2^(3^2)`, and
the exponent may itself start with a minus: `2^-1` is `2^(-1)`. A line `name = expr` is an
**assignment**; any other valid line is an **expression line**.

## Parse errors

A line that is not valid gets a parse error, reported at a column C defined from the text
alone: C is the smallest column such that the first C characters of the line are not the
beginning of any valid line.

- If there is no such column (the whole line is the beginning of a valid line, but is not
  valid itself), the error is `error at column C: unexpected end of input` with C equal to
  the length of the line plus 1 (trailing spaces count in the length).
- Otherwise, if the character at column C is not part of any token, the error is
  `error at column C: unexpected character 'c'`.
- Otherwise a token starts at column C, and the error is `error at column C: unexpected
  token 'T'`, where T is that whole token as written.

Examples: `(1 + 2` → column 7, end of input; `3 x` → column 3, token `x`; `y = x = 1` →
column 7, token `=`; `12ab + 1` → column 3, token `ab`; `1 + $2` → column 5, character `$`.

## Evaluation

A valid line is evaluated with the variables assigned by the earlier lines (initially there
are none). Values are integers.

- An integer evaluates to its value; a name to the value of that variable, or the error
  `undefined variable NAME` if no earlier line assigned it.
- A binary operator first evaluates its left operand, then its right operand, then applies
  the operation. The first error met in this order stops the line.
- `+ - *` as usual. `/` is integer division truncating toward zero (`-7 / 2` is -3);
  `%` is the remainder `a - b * (a / b)`, which has the sign of `a` (`7 % -2` is 1).
  Either with a right operand 0 → `division by zero`.
- `a ^ b` is `a` raised to the power `b`, with `0 ^ 0 = 1`; `b < 0` → `negative exponent`.
- Unary minus negates its operand.

In the tests, every line has at most 2000 characters, every integer token has at most 18 digits, every value computed (intermediate
ones included) fits in a signed 64-bit integer, and every exponent applied is at most 64.

## Output

One line per non-ignored input line, in order:

- expression line: `FORM = VALUE`;
- assignment: `NAME := FORM = VALUE`, and the variable NAME takes the value VALUE (a new
  variable, or a new value for an existing one);
- parse error: the message above;
- evaluation error: `error: MESSAGE` (an assignment with an error changes nothing).

FORM is the fully parenthesized form of the expression: an integer is written in decimal
without leading zeros (`007` → `7`), a name as written, a unary minus applied to X as `(-X)`,
a binary operation as `(L op R)` with one space on each side of the operator, where X, L and
R are themselves forms. The source's own parentheses do not appear. VALUE is in decimal.

Every output line ends with `\n`. Exit code: 0 if no line produced an error, 1 otherwise.

## Examples

### Example 1

Input:
```
1 + 2 * 3 - 4
width = 007
  height=width*3-1
area = width * height % 9
-2^2 + (-2)^2
2^3^2 / -width
-7 / 2 - 7 % -2
--width^0
  (( area ))
```

Output:
```
((1 + (2 * 3)) - 4) = 3
width := 7 = 7
height := ((width * 3) - 1) = 20
area := ((width * height) % 9) = 5
((-(2 ^ 2)) + ((-2) ^ 2)) = 0
((2 ^ (3 ^ 2)) / (-width)) = -73
(((-7) / 2) - (7 % (-2))) = -4
(-(-(width ^ 0))) = 1
area = 5
```

Exit code: 0

### Example 2

Input:
```
1 +
x = 5
(x + 2
3 x
y = x = 1
7 / (x - 5)
2 ^ (1 - x)
x + y * z

10 * $2
12ab + 1
q + 1 / 0
1 / 0 + q
x = x * x
x
```

Output:
```
error at column 4: unexpected end of input
x := 5 = 5
error at column 7: unexpected end of input
error at column 3: unexpected token 'x'
error at column 7: unexpected token '='
error: division by zero
error: negative exponent
error: undefined variable y
error at column 6: unexpected character '$'
error at column 3: unexpected token 'ab'
error: undefined variable q
error: division by zero
x := (x * x) = 25
x = 25
```

Exit code: 1
