# 04 — CSV group-by with mean and median

Read a two-column CSV, group the values by key, and print per-group statistics.
Malformed lines are reported and skipped.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
- The first line is a header. Its content is ignored.
- Every following line is a data line. A data line is **valid** when all of these hold:
  - it contains exactly one comma, splitting it into `key` and `value`;
  - `key` is non-empty and consists only of `A-Z a-z 0-9 _`;
  - `value` is an optional `-` followed by 1 to 9 decimal digits (no `+`, no spaces,
    no decimal point; leading zeros are allowed, so `007` is 7).
- An empty data line is ignored silently (it is neither valid nor counted as skipped).
- Any other data line is malformed: write a message about it to stderr (free format,
  not graded), skip it, and count it.

No trimming is applied: ` a,1` and `a, 1` are malformed.

## Output

One line per key that has at least one valid value, sorted by key in ASCII order:

```
key<TAB>count<TAB>mean<TAB>median
```

- `count` is the number of valid values for the key.
- `mean` is the arithmetic mean.
- `median` is the middle value of the sorted values; for an even count it is the
  average of the two middle values.
- `mean` and `median` are rounded to 2 decimals and printed with exactly 2 digits after the
  decimal point (e.g. `3.00`, `-0.50`). The test data never produces a mean exactly
  half-way between two 2-decimal values, nor a negative mean that would round to zero.

Then a final line `skipped K`, where K is the number of malformed lines.

Empty input (not even a header) prints only `skipped 0`. Every output line ends with `\n`. Exit code 0.

## Examples

### Example 1

Input:
```
sample,value
a,3
b,10
a,4
a,-1
b,x
c;5
b,20
```

Output:
```
a	3	2.00	3.00
b	2	15.00	15.00
skipped 2
```

Exit code: 0

### Example 2

Input:
```
group,value

zeta,7
Alpha,1
alpha,2
alpha,3
alpha,5
 alpha,9
_x,-3,4
_x,-0
1,+4
```

Output:
```
Alpha	1	1.00	1.00
_x	1	0.00	0.00
alpha	3	3.33	3.00
zeta	1	7.00	7.00
skipped 3
```

Exit code: 0
