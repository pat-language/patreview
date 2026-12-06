# 07 — Merge BED intervals per chromosome

Merge overlapping or touching genomic intervals, chromosome by chromosome.
Invalid lines are reported and skipped.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
- Lines are numbered from 1, counting every line (including ignored ones).
- An empty line, or a line whose first character is `#`, is ignored.
- Every other line must be **valid**: exactly 3 fields separated by single tab characters
  (`chrom<TAB>start<TAB>end`), where
  - `chrom` is non-empty and contains no space;
  - `start` and `end` consist of decimal digits only (no sign), with `start <= end`.
  Intervals are 0-based, half-open: `[start, end)`. `start == end` (an empty interval) is valid.
- A line that is not ignored and not valid is invalid: write `line N: invalid` to stderr
  (not graded), skip it, and count it.

## Merging

Within one chromosome, sort intervals by start (then end). Two intervals are merged when
the next one's start is `<=` the current merged interval's end — so overlapping
*and* touching intervals (`[1,5)` and `[5,8)`) merge. The merged interval runs from the
smallest start to the largest end of its members.

## Output

One line per merged interval, sorted by chromosome name (ASCII order), then by start:

```
chrom<TAB>start<TAB>end<TAB>n
```

where `n` is the number of valid input intervals merged into it. Then a final line
`invalid K` with the number of invalid lines. Every output line ends with `\n`. Exit code 0.

## Examples

### Example 1

Input:
```
chr1	100	200
chr1	150	250
chr1	250	300
chr1	400	500
chr2	10	20
```

Output:
```
chr1	100	300	3
chr1	400	500	1
chr2	10	20	1
invalid 0
```

Exit code: 0

### Example 2

Input:
```
# a comment
chr2	5	9
chr10	0	1
chr2	9	9
chr2	1	3
chr2	12	10
chr2	-1	4
chrX 1 2

chr2	2	4	name
chr2	8	12
```

Output:
```
chr10	0	1	1
chr2	1	3	1
chr2	5	12	3
invalid 4
```

Exit code: 0
