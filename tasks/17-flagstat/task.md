# 17 — SAM flag statistics

Count alignment categories from the FLAG and MAPQ columns of SAM-like records.
Malformed records are counted and skipped.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
- An empty line, or a line starting with `@` (header), is ignored.
- Every other line is a record with fields separated by single tab characters. It is
  **valid** when it has at least 11 fields, field 2 (FLAG) consists of decimal digits only
  with value 0..4095, and field 5 (MAPQ) consists of decimal digits only with value 0..255.
  Other fields are not checked. Any other record is malformed: count it and skip it.

## Statistics

Over valid records only, with FLAG bits: `0x1` paired, `0x2` proper pair, `0x4` unmapped,
`0x40` read 1, `0x80` read 2, `0x100` secondary, `0x400` duplicate, `0x800` supplementary:

| name | counts records where |
|---|---|
| `total` | every valid record |
| `mapped` | bit `0x4` is clear |
| `mapped_pct` | (not a count) `100 * mapped / total` |
| `primary_mapped` | bits `0x4`, `0x100` and `0x800` are all clear |
| `paired` | bit `0x1` is set |
| `proper_pair` | bit `0x2` is set |
| `read1` | bit `0x40` is set |
| `read2` | bit `0x80` is set |
| `secondary` | bit `0x100` is set |
| `supplementary` | bit `0x800` is set |
| `duplicate` | bit `0x400` is set |
| `mapq30` | bit `0x4` is clear and MAPQ >= 30 |
| `malformed` | (not over valid records) number of malformed records |

## Output

Exactly 13 lines, in the order of the table, each `name<TAB>value` and ending with `\n`.
`mapped_pct` is printed rounded to 2 decimals with exactly 2 digits after the point
(e.g. `66.67`, `100.00`); if `total` is 0 it is printed as `NA`. The test data never
produces a percentage exactly half-way between two 2-decimal values. Exit code 0.

## Examples

### Example 1

Input:
```
@HD	VN:1.6
r1	99	chr1	100	60	50M	=	200	150	ACGT	IIII
r1	147	chr1	200	60	50M	=	100	-150	ACGT	IIII
r2	4	*	0	0	*	*	0	0	ACGT	IIII
```

Output:
```
total	3
mapped	2
mapped_pct	66.67
primary_mapped	2
paired	2
proper_pair	2
read1	1
read2	1
secondary	0
supplementary	0
duplicate	0
mapq30	2
malformed	0
```

Exit code: 0

### Example 2

Input:
```
r1	0	chr1	1	20	4M	*	0	0	ACGT	IIII
r2	256	chr1	1	40	4M	*	0	0	ACGT	IIII
r3	2048	chr2	9	35	4M	*	0	0	ACGT	IIII
r4	1028	*	0	0	*	*	0	0	ACGT	IIII
r5	4096	chr1	1	20	4M	*	0	0	ACGT	IIII
r6	0	chr1	1	20	4M	*	0	0	ACGT
r7	0x10	chr1	1	20	4M	*	0	0	ACGT	IIII
r8	16	chr1	1	256	4M	*	0	0	ACGT	IIII
r9	1	chr1	1	30	4M	*	0	0	ACGT	IIII	NM:i:0
```

Output:
```
total	5
mapped	4
mapped_pct	80.00
primary_mapped	2
paired	1
proper_pair	0
read1	0
read2	0
secondary	1
supplementary	1
duplicate	1
mapq30	3
malformed	4
```

Exit code: 0
