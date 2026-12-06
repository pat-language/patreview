# 04 — JSON subset validator and pretty-printer

Read a sequence of documents written in a strict subset of JSON. Print each valid one in a
canonical pretty-printed form; for each invalid one, report the position of its first error.

## Input

The input is ASCII; lines are terminated by `\n`, and the input, when non-empty, ends with
`\n`. Lines are numbered from 1.

A line that is exactly `---` is a **separator**. The separators split the input into
**documents**: a document is the text of the lines between two consecutive separators (or
between the start of the input and the first separator, or between the last separator and
the end of the input), each line with its `\n`. There is always one more document than
separators, so a document may be empty (an empty input is one empty document). Within a
document, newlines are ordinary whitespace.

## Grammar

```
document := ws value ws
value    := object | array | string | number | "true" | "false" | "null"
object   := "{" ws "}" | "{" member ("," member)* "}"
member   := ws string ws ":" ws value ws
array    := "[" ws "]" | "[" element ("," element)* "]"
element  := ws value ws
ws       := zero or more of: space, tab, newline (\n)
```

Nothing else is whitespace (a carriage return is not).

- **string**: `"`, then any number of characters, then `"`. A character is either a
  backslash escape or any character other than `"`, `\` and the **control characters**
  (codes 0 to 31, and 127). The escapes are exactly `\"` `\\` `\/` `\b` `\f` `\n` `\r` `\t`,
  standing for `"`, `\`, `/`, backspace (8), form feed (12), newline (10), carriage return
  (13) and tab (9). There is no `\u` escape. The **value** of a string is its sequence of
  characters after decoding the escapes.
- **number**: an optional `-`, then either `0` or a digit `1-9` followed by any number of
  digits. No `+`, no fraction, no exponent, no leading zeros. Numbers have any number of digits;
  they are never converted, only copied as written (`-0` stays `-0`).
- **object**: no two members of one object may have keys with equal values (`"/"` and
  `"\/"` are equal keys).

Nesting depth is at most 100.

## Errors

Each document is checked on its own, read left to right. The first point where it becomes
invalid determines the error, which is reported at a position:

- a **syntax error** is reported at the first character at which the text stops being
  the beginning of some valid document, or at the end of the document if its whole text is
  the beginning of a valid document without being one;
- a **duplicate key** is detected when the closing `"` of a key equal to an earlier key
  of the same object is read, and is reported at the position of that key's opening `"`.

A position is reported as the line and column of the input it falls on: the column is the
number of characters between the start of that line and the position, plus 1. The end of a
document is the position just after its last character: since a non-empty document ends
with `\n`, that is column 1 of the line following its last line (the next separator's line,
or the line after the last line of the input); for an empty document it is column 1 of the
line where the document would have started (the line after the preceding separator, or
line 1).

The message depends on what the reader was doing at the position. At the end of the
document it is always `unexpected end of input`. Otherwise:

| the reader was | message |
|---|---|
| expecting a value (start of the document, after `:`, after `[`, after `,` in an array) | `expected value` |
| expecting a key (after `{`, after `,` in an object) | `expected key` |
| expecting `:` after a key | `expected ':'` |
| after a value inside an array | `expected ',' or ']'` |
| after a value inside an object | `expected ',' or '}'` |
| after the complete top-level value of the document | `trailing content` |
| inside a string, at a control character | `control character in string` |
| inside a string, at the character following a `\` (even a control character) | `invalid escape` |
| inside `true`, `false` or `null`, at a wrong letter | `invalid literal` |
| after a `-`, at a non-digit | `invalid number` |
| right after a number, at one of `. e E 0-9` | `invalid number` |
| at a duplicate key | `duplicate key K` |

In the last row K is the key printed as an output string (see below). The "right after a
number" row applies only to the character immediately following the number's last digit,
and there it takes precedence over the three "after a value" rows (`[0 1]` is
`expected ',' or ']'` at the `1`; `[01]` and `01` are `invalid number` at the `1`).

The output for an invalid document is the single line `error at line L, column C: MESSAGE`.

## Output

The outputs of the documents are printed in input order, with a line `---` between two
consecutive documents' outputs. Exit code: 1 if at least one document is invalid, else 0.

A valid document's output is its value, printed with these rules:

- `true`, `false`, `null` and numbers are printed as written.
- A string is printed as `"`, its value with `"` written `\"`, `\` written `\\`,
  backspace `\b`, form feed `\f`, newline `\n`, carriage return `\r`, tab `\t`, every
  other character as itself (`/` is not escaped), then `"`.
- An empty array is `[]`, an empty object is `{}`.
- A non-empty array whose elements are all strings, numbers, `true`, `false` or `null` is
  printed on one line: `[`, the elements separated by `, `, `]` (as in `[1, "a", null]`).
- Any other array is printed over several lines: the `[` ends its line; then each element
  starts on a new line, indented two spaces more than the line holding the `[`, and every
  element but the last is followed by `,` (at the end of the element's last line); then `]`
  on its own line, indented like the line holding the `[`.
- A non-empty object is printed in the same way with `{` and `}`, each member as `"key": value`
  (the key printed as a string, then `: `, then the value, whose first line continues
  this line). Members are sorted by key value, lexicographically by character codes (`"B"` before
  `"a"`, `"a"` before `"ab"`, `"\n"` before `" "`).
- The top-level value starts at column 1 without indentation. Every line ends with `\n`.

## Examples

### Example 1

Input:
```
{"name": "x\/y", "list": [3, -0, "a\tb", true],
 "nest": [[], {}, {"b": null, "B": [[1]]}], "esc": "q\"\\"}
```

Output:
```
{
  "esc": "q\"\\",
  "list": [3, -0, "a\tb", true],
  "name": "x/y",
  "nest": [
    [],
    {},
    {
      "B": [
        [1]
      ],
      "b": null
    }
  ]
}
```

Exit code: 0

### Example 2

Input:
```
{
  "a": [1, 2],
  "b": {"x": 1, "\/": 2, "/": 3.5}
}
---
[1, 2.5]
---
  "esc\qape"
---
[01, 2]
---
{"k": tru}
---
[1,
 2,]
---
{"a": 1 "b": 2}
---
"ok"
---
"x" "y"
---
{"a": [1,
```

Output:
```
error at line 3, column 26: duplicate key "/"
---
error at line 6, column 6: invalid number
---
error at line 8, column 8: invalid escape
---
error at line 10, column 3: invalid number
---
error at line 12, column 10: invalid literal
---
error at line 15, column 4: expected value
---
error at line 17, column 9: expected ',' or '}'
---
"ok"
---
error at line 21, column 5: trailing content
---
error at line 24, column 1: unexpected end of input
```

Exit code: 1
