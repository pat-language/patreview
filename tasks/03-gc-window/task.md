# 03 — Sliding-window GC content

Compute the GC fraction of fixed-size windows sliding along one DNA sequence.

## Input

- Lines are terminated by `\n`; the input ends with `\n`. ASCII only.
- The first line is `W S`: window size and step, two positive integers separated by one space.
- All following lines, concatenated in order (without their `\n`), form one sequence.
  The characters are only `A C G T N a c g t n`. There may be zero sequence lines,
  and sequence lines may be empty.

## Computation

Number the sequence positions from 0. Windows start at positions 0, S, 2S, 3S, …
and a window starting at `p` covers positions `p` to `p+W-1`. Only windows that fit
entirely in the sequence (`p + W <= L`, with `L` the sequence length) are reported.

The GC fraction of a window is (number of `G`, `C`, `g`, `c` in the window) / W.
`N`/`n` count in W but not as GC.

## Output

One line per window, in order of start position:

```
start<TAB>end<TAB>gc
```

- `start` is the 1-based position of the first base of the window (`p + 1`).
- `end` is the 1-based position of its last base (`p + W`).
- `gc` is the GC fraction rounded to 4 decimals and printed with exactly 4 digits
  after the decimal point (e.g. `0.5000`, `0.3333`, `1.0000`). The test data never
  produces a value exactly half-way between two 4-decimal values.

If the sequence is shorter than W, print nothing. Every output line ends with `\n`. Exit code 0.

## Examples

### Example 1

Input:
```
4 2
ACGTGG
CCAT
```

Output:
```
1	4	0.5000
3	6	0.7500
5	8	1.0000
7	10	0.5000
```

Exit code: 0

### Example 2

Input:
```
3 4
GgcaTnCCa
AT
```

Output:
```
1	3	1.0000
5	7	0.3333
9	11	0.0000
```

Exit code: 0
