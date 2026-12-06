# 06 — Integer matrix product

Read two integer matrices A and B and print their product A × B.

## Input

- Lines are terminated by `\n`; the input ends with `\n`. ASCII only.
- Well-formed input consists of exactly these lines, in order, and nothing else:
  1. `r c` — the dimensions of A;
  2. r lines, each holding the c entries of one row of A;
  3. `p q` — the dimensions of B;
  4. p lines, each holding the q entries of one row of B.
- Tokens on a line are separated by one or more spaces (no tabs). A line may not be empty.
- A dimension is a token of decimal digits only, with value >= 1.
- An entry is an optional `-` followed by decimal digits (`+3` and `3.0` are not entries).
- In the tests, dimensions are at most 100 and |entries| at most 1000, so every result fits easily in a 64-bit integer.

## Output

- If the input is not well-formed in any way (wrong number of tokens on a line, a bad
  token, a missing line, an extra line, an empty line), print `malformed input` and exit with code 2.
  This check is done on the whole input first and takes precedence over the next one.
- Otherwise, if `c != p`, print `dimension mismatch` and exit with code 1.
- Otherwise print the r × q product: r lines, each with q integers separated by single
  spaces, and exit with code 0.

Every output line ends with `\n`.

## Examples

### Example 1

Input:
```
2 3
1 2 3
4 5 6
3 2
7 8
9 10
11 -12
```

Output:
```
58 -8
139 10
```

Exit code: 0

### Example 2

Input:
```
2 2
1 0
0 1
3 1
5
6
7
```

Output:
```
dimension mismatch
```

Exit code: 1
