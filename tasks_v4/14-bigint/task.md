# 14 — Arbitrary-precision integer calculator

Evaluate one binary operation on integers of up to 1000 digits per input line, exactly.
A line with an error prints an error message; evaluation continues with the next line.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
Tokens are separated by one or more spaces; a line may have leading or trailing spaces.
A line with no token (empty, or only spaces) is ignored: it produces no output.

Every other line is an expression of exactly three tokens: `A OP B`.

- A **number** is an optional `-` followed by one or more decimal digits (`7`, `-12`, `007`,
  `-0`). Leading zeros are allowed and ignored; `-0` and `-000` are zero. (`+5`, `--5`, `5-`,
  `1.0`, `-` are not numbers.)
- **OP** is one of `+ - * / % ^ < = >`.

In the tests, every number has at most 1000 digits (leading zeros included), and the result
of every line that has no error has at most 4000 digits.

## Operations

- `+`, `-`, `*`: sum, difference, product.
- `/`: integer division **truncating toward zero**: `7 / 2` → 3, `-7 / 2` → -3,
  `7 / -2` → -3, `-7 / -2` → 3.
- `%`: the remainder matching that division, `A - B * (A / B)`; it is zero or has the sign
  of A: `-7 % 2` → -1, `7 % -2` → 1. (This is not the floored division and modulo that some
  languages provide as their built-in `//` and `%`.)
- `^`: A raised to the power B, for 0 ≤ B ≤ 9999. `0 ^ 0` is 1.
- `<`, `=`, `>`: comparison of the two values; the result is `true` or `false`.

## Errors

The checks are made in this order; the first failing one gives the line's output:

1. The line does not have exactly three tokens → `error: expected 3 tokens, found K`
   (K is the number of tokens).
2. A is not a number → `error: bad number A`.
3. OP is not an operator → `error: bad operator OP`.
4. B is not a number → `error: bad number B`.
5. OP is `/` or `%` and B is zero → `error: division by zero`.
6. OP is `^` and B is negative or greater than 9999 → `error: bad exponent`. (B may have many
   digits: `1 ^ 123456789012345678901234567890` is this error; `2 ^ 0010` is 1024.)

Tokens are printed as they appear in the input.

## Output

One line per non-ignored input line, in order. A numeric result is printed in canonical
decimal form: no leading zeros, a `-` sign only for a negative value, zero printed as `0`
(never `-0`). Every output line ends with `\n`. Exit code: 0 if no line produced an error,
1 otherwise.

## Examples

### Example 1

Input:
```
12345678901234567890 * 98765432109876543210
-00012 + 5
100000000000000000000 - 1
-7 / 2
-7 % 2
7 % -2
-2 ^ 65
-123456789123456789123456789 / 987654321
-123456789123456789123456789 % 987654321
99999999999999999999 < 100000000000000000000
-0 = 0
```

Output:
```
1219326311370217952237463801111263526900
-7
99999999999999999999
-3
-1
1
-36893488147419103232
-124999998985937499
-173610
true
true
```

Exit code: 0

### Example 2

Input:
```
1 + 2 + 3

+5 * 2
5 ** 2
4 / x
4 / -000
2 ^ -3
2 ^ 10000
0 ^ 0
   -3   *   4   
1 % 0 extra
```

Output:
```
error: expected 3 tokens, found 5
error: bad number +5
error: bad operator **
error: bad number x
error: division by zero
error: bad exponent
error: bad exponent
1
-12
error: expected 3 tokens, found 4
```

Exit code: 1
