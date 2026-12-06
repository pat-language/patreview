# 17 — Canonical Huffman encoder and decoder

Process a sequence of jobs. An `ENCODE` job builds a Huffman code for a text, prints its
canonical code table and the encoded bit stream; a `DECODE` job rebuilds the canonical code
from a table of code lengths and decodes a bit stream.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. Apart from the line
ends, the input contains only printable ASCII characters (codes 32 to 126). Lines are numbered
from 1 over the whole input.

A **number** is `0`, or a digit `1`-`9` followed by at most 8 more digits (no sign, no leading
zero). Tokens on a line are separated by exactly one space, with no leading or trailing space.

The input is a sequence of jobs, one after the other with nothing between them:

- **ENCODE job**: a line `ENCODE K` (K a number), followed by K lines of text. These K lines
  can hold anything, an empty line or a line reading `DECODE` included. The text to encode
  is these K lines, each followed by its `\n`: a sequence of bytes (K = 0 gives the empty text).
- **DECODE job**: the lines
  - `DECODE`
  - `symbols K` (K a number)
  - K lines `SYM LEN`: SYM is a number equal to 10 or between 32 and 126 (a byte value), LEN a
    number between 1 and 32 (its code length). They may come in any order.
  - `bits N` (N a number)
  - `data H`: H is `-` or one or more lowercase hexadecimal digits (`0`-`9`, `a`-`f`).

## Huffman code lengths (ENCODE)

Count the occurrences of each byte value in the text. Every byte value that occurs is a
**symbol**; its count is its weight.

- No symbol (empty text): the table is empty.
- One symbol: its code length is 1.
- Otherwise, build a tree. Each symbol is a leaf node with its weight, and with order equal to
  its byte value. Repeatedly remove the two nodes with the smallest `(weight, order)` pairs
  (compared as pairs: weight first, then order) and replace them by a new node whose weight
  is the sum of their weights and whose order is 256 + c, where c counts the nodes created
  before it (the first created node has order 256, the next 257, and so on). Stop when one
  node remains. A symbol's code length is the depth of its leaf (the number of nodes created
  above it).

## Canonical codes (ENCODE and DECODE)

Sort the symbols by code length, then by byte value. The first symbol gets the code made of
LEN zero bits. Each next symbol's code is the previous code read as a binary number, plus 1,
then followed by as many 0 bits as its length exceeds the previous length. Example: lengths
`97:1 98:3 100:3 114:3 10:4 99:4` give `97=0 98=100 100=101 114=110 10=1110 99=1111`.

## ENCODE output

```
symbols K
SYM LEN CODE      (one line per symbol, in canonical order)
bits N
data H
```

CODE is the symbol's code written with `0` and `1`. The bit stream is the concatenation of the
codes of the text's bytes in order; N is its length. H writes it in hexadecimal: the stream is
padded with 0 bits at its end to a multiple of 4 bits, and each group of 4 bits, first bit most
significant, is one lowercase hex digit. When N is 0, H is `-`.

## DECODE

A DECODE job is checked in this order; the first failing check gives its output line
`error: MESSAGE`:

1. A SYM appears on two lines → `duplicate symbol S`, for the first symbol line (in input
   order) whose SYM appeared on an earlier line.
2. The sum over all symbol lines of 2^(−LEN) exceeds 1 → `oversubscribed code`. (A sum
   below 1 is allowed.)
3. The number of hex digits in H (0 for `-`) is not N/4 rounded up → `bit count mismatch`.
4. Read H as bits as above: one of the bits after the first N is 1 → `nonzero padding`.
5. Decode the first N bits with the canonical codes, from the first bit: read bits one at a
   time, accumulating them; as soon as the accumulated bits equal a code, output its symbol
   and start accumulating again. If the accumulated bits stop being the beginning of any code
   → `invalid code at bit P`, where P is the position of the bit just read (the first bit of
   the stream is position 0). If the N bits end while bits are accumulated → `truncated code`.

Otherwise the job's output is one line `text "T"`, where T is the decoded bytes with `\` written
as `\\`, `"` as `\"`, and the newline byte (10) as `\n` (backslash and the letter n); every other
byte is written as itself. An empty result gives `text ""`.

## Malformed input

The lines are read in order, and each must have the form the job grammar expects at that point
(a job's first line must be `ENCODE K` or `DECODE`). The first line that does not, or the line
after the last one if the input ends inside a job, is malformed: the output line
`error: malformed line L` (L its line number) is printed and processing stops. The jobs before
it have been processed and printed normally. A DECODE job's checks above are made once all of
its lines are read, so its output comes before a malformed line found in a later job.

## Output and exit code

The jobs' outputs, in input order; an empty input prints nothing. Every output line ends with
`\n`. Exit code: 2 if a malformed line was found; otherwise 1 if a DECODE job failed one of its
checks; otherwise 0.

## Examples

### Example 1

Input:
```
ENCODE 2
abracadabra
say "hi"
ENCODE 0
DECODE
symbols 4
98 2
92 3
97 1
10 3
bits 10
data 5d8
ENCODE 2


```

Output:
```
symbols 12
97 2 00
114 3 010
10 4 0110
32 4 0111
34 4 1000
98 4 1001
99 4 1010
100 4 1011
104 4 1100
105 4 1101
115 4 1110
121 4 1111
bits 70
data 251459286e3de33618
symbols 0
bits 0
data -
text "ab\\a\n"
symbols 1
10 1 0
bits 2
data 0
```

Exit code: 0

### Example 2

Input:
```
DECODE
symbols 3
97 1
98 1
97 2
bits 1
data 0
DECODE
symbols 3
97 1
98 1
99 1
bits 9
data 00
DECODE
symbols 2
97 1
98 1
bits 9
data 00
DECODE
symbols 2
97 1
98 1
bits 6
data 01
DECODE
symbols 2
97 1
98 2
bits 4
data 6
DECODE
symbols 3
97 2
98 2
99 2
bits 6
data 1c
DECODE
symbols 2
97 1
98 2
bits 2
data 4
DECODE
symbols 2
97 1
98 2
bits 4
data 8
DECODE
symbols 0
bits 0
data -
DECODE
symbols 1
97 1
bits 4
data A
ENCODE 1
never
```

Output:
```
error: duplicate symbol 97
error: oversubscribed code
error: bit count mismatch
error: nonzero padding
error: invalid code at bit 2
error: invalid code at bit 5
error: truncated code
text "baa"
text ""
error: malformed line 60
```

Exit code: 2
