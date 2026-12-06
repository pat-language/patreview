# 18 — Longest open reading frame in the forward frames

For each DNA record, find the longest open reading frame (ORF) in the three forward
reading frames and print its position and its protein translation.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
- FASTA: a line starting with `>` starts a record; the record's **id** is the text after `>` up
  to (not including) the first space or tab, or to the end of the line. The record's sequence
  is the concatenation of the following non-header lines. Empty lines are ignored.
- Sequences contain only uppercase `A C G T`. The input is empty or starts with a header.

## Definitions

Positions are 1-based. Frame f (f = 1, 2, 3) reads codons starting at positions f, f+3, f+6, …
(only complete codons). An **ORF** in frame f is a start codon `ATG` at position p in that frame,
followed — in the same frame — by a stop codon (`TAA`, `TAG` or `TGA`) at position s > p,
with no stop codon in between. The ORF spans positions p to `s + 2` (stop included);
its length is `s + 2 - p + 1`. An `ATG` with no in-frame stop after it does not start an ORF.

The **longest ORF** of a record is the one with the greatest length over all three frames;
among equal lengths, the one with the smallest start position p. (ORFs nested in a longer
ORF of the same frame, from a later `ATG`, are shorter and never chosen.)

The protein is the translation of the codons from p up to, but excluding, the stop codon,
using the standard genetic code. With the bases ordered `T C A G`, codon `xyz` maps to the
character at index `16*i(x) + 4*i(y) + i(z)` (with `i(T)=0, i(C)=1, i(A)=2, i(G)=3`) of:

```
FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG
```

(`*` marks the stop codons; the protein never contains one.)

## Output

One line per record, in input order:

```
id<TAB>frame<TAB>start<TAB>end<TAB>aa_length<TAB>protein
```

with `start = p`, `end = s + 2`, `aa_length` the number of amino acids of the protein
(at least 1, since it starts with `M`). If a record has no ORF, print `id<TAB>none`.
Every output line ends with `\n`. Exit code 0.

## Examples

### Example 1

Input:
```
>orf1 test record
CCATGAAATTTTAGCC
>noorf
ATGAAACCC
```

Output:
```
orf1	3	3	14	3	MKF
noorf	none
```

Exit code: 0

### Example 2

Input:
```
>x
ATGATGTAAATGCCCGGGTGA
>y	desc
AATGTTTTGA
TGAAATAG

>z
```

Output:
```
x	1	10	21	3	MPG
y	2	2	10	2	MF
z	none
```

Exit code: 0
