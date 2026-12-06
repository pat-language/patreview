# 14 — Integer histogram with ASCII bars

Bin integers into fixed-width bins and draw a histogram with `#` bars. Lines that are not
integers are counted and skipped.

## Input

- Lines are terminated by `\n`; the input ends with `\n`. ASCII only.
- The first line is the bin width B, a positive integer (always well-formed).
- Every following line must be an integer: an optional `-` followed by 1 to 12 decimal digits,
  nothing else (no spaces, no `+`). Any other line — including an empty one — is invalid:
  report it on stderr (free format, not graded), skip it, and count it.

## Bins

A value x falls in bin `k = floor(x / B)` (rounding toward negative infinity, so with B = 10,
`-1` is in bin -1 and `-10` is in bin -1, `-11` in bin -2). Bin k covers the values
`k*B` to `k*B + B - 1`.

## Output

If there is at least one valid value, print one line for **every** bin from the smallest
occupied bin to the largest occupied bin, inclusive (empty bins in between are printed with
count 0), in increasing order:

```
lo<TAB>hi<TAB>count<TAB>bar
```

- `lo = k*B`, `hi = k*B + B - 1`;
- `count` = number of valid values in the bin;
- `bar` = the character `#` repeated `floor(count * 40 / maxcount)` times, where `maxcount`
  is the largest count of any bin (computed exactly with integers). The bar may be empty;
  the tab before it is still printed.

Then a final line `invalid N`, with N the number of invalid lines. With no valid value, the
output is only that final line. Every output line ends with `\n`. Exit code 0.

## Examples

### Example 1

Input:
```
10
3
7
12
-1
-10
-11
x
35
```

Output:
```
-20	-11	1	####################
-10	-1	2	########################################
0	9	2	########################################
10	19	1	####################
20	29	0	
30	39	1	####################
invalid 1
```

Exit code: 0

### Example 2

Input:
```
3
5
5
5
5
5
4
6

+7
7 
-0
```

Output:
```
0	2	1	######
3	5	6	########################################
6	8	1	######
invalid 3
```

Exit code: 0
