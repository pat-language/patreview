# 05 — FASTQ filtering by length and mean quality

Filter FASTQ records, keeping those that are long enough and of sufficient mean
base quality. Stop with an error at the first malformed record.

## Input

- Lines are terminated by `\n`; the input ends with `\n`. ASCII only.
- The first line is `minlen minq`: two integers separated by one space, `minlen >= 1`, `minq >= 0`.
- The remaining lines form consecutive records of exactly 4 lines each. Record number
  R (counting from 1) occupies lines `4R-2 .. 4R+1` of the input. A record is **well-formed** when:
  1. its 1st line starts with `@`;
  2. its 2nd line (the sequence) consists only of `A C G T N` (it may be empty);
  3. its 3rd line starts with `+`;
  4. its 4th line (the qualities) has the same length as the sequence and consists only of
     characters with ASCII codes 33 to 126 inclusive.
- If fewer than 4 lines remain for the last record, that record is malformed (truncated).

## Processing

Process records in order. The quality of a base is (ASCII code of its quality
character) − 33. A well-formed record of length L is **kept** when
`L >= minlen` and the sum of its base qualities is `>= minq * L` (that is, its mean
quality is at least `minq`; compare exactly, with integers).

- Each kept record is written to stdout as 4 lines: the 1st line unchanged, the
  sequence, a line containing only `+`, and the quality line.
- Records that are not kept produce no output.
- At the first malformed record R: stop processing, write `error: malformed record R`
  to stderr, and exit with code 2. Records kept before it have already been written to stdout.
- If every record is well-formed, exit with code 0. You may write a summary to stderr.

Every output line ends with `\n`. Input with no record after the first line prints nothing and exits 0.

## Examples

### Example 1

Input:
```
4 30
@r1 lane1
ACGTAC
+r1 lane1
IIIIII
@r2
ACG
+
III
@r3
ACGTN
+
IIII#
```

Output:
```
@r1 lane1
ACGTAC
+
IIIIII
@r3
ACGTN
+
IIII#
```

Exit code: 0

(`I` is quality 40 and `#` is 2: r3 sums to 162 >= 30 × 5. r2 is too short.)

### Example 2

Input:
```
1 20
@a
AC
+
5?
@b
ACG
+
!!!
@c
ACGT
+
IIII
@d
ACGT
-
IIII
@e
A
+
I
```

Output:
```
@a
AC
+
5?
@c
ACGT
+
IIII
```

Exit code: 2
