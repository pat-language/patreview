# 20 — Streaming mean and variance per key

Maintain running statistics (count, mean, sample variance) per key over a stream of
values, answer queries in the middle of the stream, and print a final summary.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
- Tokens are separated by one or more spaces. A line with no token is ignored.
- A key is one or more characters from `A-Z a-z 0-9 _`.
- A **value line** is two tokens `KEY VALUE`, where VALUE is an optional `-` followed by 1 to 7
  decimal digits (an integer). It adds the value to KEY's statistics. In the tests, every
  value is between -1000 and 1000.
- A **query line** is two tokens `? KEY`. It prints KEY's statistics at this point of the stream.
- Any other line is malformed: write a message to stderr (free format, not graded), skip it, and count it.

## Statistics

For a key with n values x1..xn:

- `mean = (x1 + ... + xn) / n`;
- `var` = the **sample** variance `sum((xi - mean)^2) / (n - 1)`, defined for n >= 2.

Welford's online algorithm computes both in one pass; any method giving the same values
to the printed precision is fine.

## Output

A statistics line has the form

```
KEY<TAB>n<TAB>mean<TAB>var
```

where `mean` and `var` are rounded to 4 decimals and printed with exactly 4 digits after
the point. `var` is printed as `NA` when n = 1. For a key with no value yet (n = 0), the line
is `KEY<TAB>0<TAB>NA<TAB>NA`. The test data never produces a mean or variance whose exact
value is half-way between two 4-decimal values, nor a negative mean that would round to zero.

Print, in this order:

1. one statistics line for each query line, in input order (a query reports the values seen
   **before** it);
2. a line `== final`;
3. one statistics line per key that has at least one value, sorted by key in ASCII order;
4. a line `malformed K`, with K the number of malformed lines.

Every output line ends with `\n`. Exit code 0.

## Examples

### Example 1

Input:
```
a 1
a 2
? a
b 10
a 6
? b
? zz
```

Output:
```
a	2	1.5000	0.5000
b	1	10.0000	NA
zz	0	NA	NA
== final
a	3	3.0000	7.0000
b	1	10.0000	NA
malformed 0
```

Exit code: 0

### Example 2

Input:
```
x 5
x 1.5
x  -3
? x
x
y 7 8
? x y
x 0
X 100
?  X
```

Output:
```
x	2	1.0000	32.0000
X	1	100.0000	NA
== final
X	1	100.0000	NA
x	3	0.6667	16.3333
malformed 4
```

Exit code: 0
