# 01 — Reverse complement of FASTA records

Read FASTA records on stdin and write, for each record, its reverse complement.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
- A line starting with `>` is a header and starts a new record.
- Every other non-empty line is a sequence line of the current record. The record's
  sequence is the concatenation of its sequence lines, in order.
- Empty lines are ignored wherever they appear.
- Sequence characters are only `A C G T N a c g t n`.
- The input is either empty or its first non-empty line is a header.

## Output

For each record, in input order:

1. The header line, exactly as it appeared in the input (including the `>` and any text after it).
2. The reverse complement of the sequence, wrapped into lines of exactly 60 characters;
   the last line holds the remaining 1–60 characters. A record with an empty sequence
   produces no sequence line at all.

The complement maps `A`↔`T`, `C`↔`G`, `N`→`N`, and preserves case
(`a`↔`t`, `c`↔`g`, `n`→`n`).

Every output line ends with `\n`. Empty input produces empty output. Exit code 0.

## Examples

### Example 1

Input:
```
>seq1 test
ACGTTGCA
AAC
>seq2
```

Output:
```
>seq1 test
GTTTGCAACGT
>seq2
```

Exit code: 0

### Example 2

Input:
```
>mixed case

acgtNNAAAAAAAAAACCCCCCCCCCGGGGGGGGGGTTTTTTTTTTACGTACGTACGTACGTAC
GGGGgg
```

Output:
```
>mixed case
ccCCCCGTACGTACGTACGTACGTAAAAAAAAAACCCCCCCCCCGGGGGGGGGGTTTTTT
TTTTNNacgt
```

Exit code: 0
