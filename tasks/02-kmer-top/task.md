# 02 — Top canonical k-mers

Count canonical k-mers in a set of DNA sequences and print the N most frequent.

## Input

- Lines are terminated by `\n`; the input ends with `\n`. ASCII only.
- The first line is `k N`: two integers separated by one space, `1 <= k <= 12`, `N >= 1`.
- Every following line is one sequence made only of the characters `A C G T N`
  (uppercase). A sequence line may be empty. Each line is an independent sequence:
  k-mers never span two lines.

## Counting

- A k-mer is a substring of length `k` of one sequence line that contains only
  `A`, `C`, `G`, `T` (a window containing an `N` is not counted).
- Every window position is counted, overlapping windows included.
- The reverse complement of a k-mer is obtained by reversing it and mapping
  `A`↔`T`, `C`↔`G`.
- The canonical form of a k-mer is the lexicographically smaller (plain ASCII
  comparison) of the k-mer and its reverse complement. A k-mer and its reverse
  complement are counted together under the canonical form.

## Output

Up to N lines `kmer<TAB>count`, where `kmer` is a canonical k-mer and `count`
its total count, sorted by count descending, then by k-mer ascending (ASCII).
If fewer than N distinct canonical k-mers exist, print them all. If there are
none, print nothing. Every output line ends with `\n`. Exit code 0.

## Examples

### Example 1

Input:
```
2 3
ACGT
TTAN
```

Output:
```
AC	2
AA	1
CG	1
```

Exit code: 0

Windows: `AC`, `CG`, `GT` (canonical `AC`), `TT` (canonical `AA`), `TA`; `AN` contains
`N` and is skipped. `AA`, `CG` and `TA` tie at 1 and are ordered by k-mer; `TA` is cut by N = 3.

### Example 2

Input:
```
3 10
AAAGTTTNCCC

GGGA
```

Output:
```
AAA	2
CCC	2
AAC	1
AAG	1
ACT	1
GGA	1
```

Exit code: 0
