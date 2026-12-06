# 08 — Edit distance with one optimal alignment

Compute the Levenshtein distance between two strings and print one optimal
alignment, chosen by a fixed traceback rule.

## Input

Exactly two lines, each terminated by `\n`: string `a` then string `b`. Each string
consists only of ASCII letters (`A-Z a-z`, case-sensitive) and may be empty (an empty line).
Each string has at most 1000 characters.

## Distance

Use unit costs: substitution of one character by a different one costs 1, insertion 1,
deletion 1, keeping an identical character costs 0. With `n = len(a)`, `m = len(b)`,
define the table `D` for `0 <= i <= n`, `0 <= j <= m`:

- `D[i][0] = i`, `D[0][j] = j`
- `D[i][j] = min(D[i-1][j-1] + (a[i-1] != b[j-1] ? 1 : 0), D[i-1][j] + 1, D[i][j-1] + 1)`

The distance is `D[n][m]`.

## Traceback rule

Start at `(i, j) = (n, m)` and repeat while `i > 0` or `j > 0`, taking the **first**
applicable move in this order:

1. **diagonal** — if `i > 0`, `j > 0` and `D[i][j] == D[i-1][j-1] + (a[i-1] != b[j-1] ? 1 : 0)`:
   column `(a[i-1], b[j-1])`, then `i -= 1, j -= 1`;
2. **up** — if `i > 0` and `D[i][j] == D[i-1][j] + 1`: column `(a[i-1], '-')`, then `i -= 1`;
3. **left** — otherwise: column `('-', b[j-1])`, then `j -= 1`.

The columns are produced from the end of the alignment to its start; the alignment is
their reverse.

## Output

Four lines, each ending with `\n`:

1. the distance;
2. the top row of the alignment (characters of `a`, with `-` for gaps);
3. the match row: for each column, `|` if the two characters are equal, `*` if they are two
   different letters, and a space ` ` if one side is a gap;
4. the bottom row (characters of `b`, with `-` for gaps).

The three alignment rows have the same length. When both strings are empty, lines 2–4
are empty. Exit code 0.

## Examples

### Example 1

Input:
```
kitten
sitting
```

Output:
```
3
kitten-
*|||*| 
sitting
```

Exit code: 0

(The match row ends with a space: the last column is a gap.)

### Example 2

Input:
```
GATTACA
GCATGCU
```

Output:
```
4
GATTACA
|**|*|*
GCATGCU
```

Exit code: 0
