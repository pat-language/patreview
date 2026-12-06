# 15 — Run-length encoding and decoding

Encode or decode each input line with run-length encoding.

## Input

- Lines are terminated by `\n`; the input ends with `\n`. ASCII only.
- The first line is the mode. Every following line is processed independently.
- In what follows, a **symbol** is any character with ASCII code 33 to 126 inclusive that is
  not a decimal digit (so letters, punctuation; not space, not digits).

## Modes

- **`encode`**: the line must consist of symbols only (an empty line is allowed). Split it into
  maximal runs of identical symbols and write each run as its length in decimal followed by
  the symbol. Every run is written with its count, even a run of 1:
  `AAAB` → `3A1B`, `aA` → `1a1A`, an empty line → an empty line.
- **`decode`**: the line must be a sequence of zero or more pairs `count symbol`, where `count` is
  a decimal number without leading zero (`[1-9][0-9]*`). Each pair expands to `count` copies
  of the symbol: `3A1B` → `AAAB`. Adjacent pairs may repeat a symbol (`2A3A` → `AAAAA`).
  An empty line decodes to an empty line. In the tests, every count is at most 10000.

A line that does not follow the rule of the mode — in encode mode, a line containing a
non-symbol (digit, space, …); in decode mode, a count of `0` or with a leading zero, a missing
count, a missing symbol, a non-symbol character — produces the output line `error`.

## Output

- If the first line is neither exactly `encode` nor exactly `decode`, print `error: unknown mode`
  and exit with code 2 (process nothing else).
- Otherwise print exactly one output line per following input line, each ending with `\n`.
  Exit code 1 if at least one line produced `error`, otherwise 0.

## Examples

### Example 1

Input:
```
encode
AAAB
aA

zzzzzzzzzzzz!!
```

Output:
```
3A1B
1a1A

12z2!
```

Exit code: 0

### Example 2

Input:
```
decode
3A1B
12z2!
2A3A
0A
03A
A
3
3A 2B
1-1+

```

Output:
```
AAAB
zzzzzzzzzzzz!!
AAAAA
error
error
error
error
error
-+

```

Exit code: 1
