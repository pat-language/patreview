# 11 — Regular expressions with leftmost-longest matching

Compile simple regular expressions and report, for each subject line, its leftmost-longest
match.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only; every
line consists of printable characters (codes 32 to 126) and may be empty.

- A line that begins with `/` is a **pattern line**. It always ends with another `/` (it
  has at least two characters); the **pattern** is the text between the first and the last
  character (it may itself contain `/`, and may be empty).
- Every other line is a **subject** of the nearest pattern line above it. The input, when
  non-empty, begins with a pattern line.

Patterns have at most 60 characters and subjects at most 200.

## Pattern syntax

Columns are counted in the pattern, from 1 (the character right after the opening `/`).

```
pattern  := branch ("|" branch)*
branch   := piece*                    (a branch may be empty)
piece    := atom quantifier* | anchor
atom     := literal | "." | escape | class | "(" pattern ")"
quantifier := "*" | "+" | "?"
anchor   := "^" | "$"
```

- Outside a class, the special characters are `\ . [ ( ) * + ? | ^ $`. Every other
  character, including `]`, `-` and `/`, is a **literal** matching itself.
- An **escape** is `\` followed by one of the **escapable** characters
  `\ . [ ] ( ) * + ? | ^ $ -`; it is a literal matching that character.
- `.` matches any one character.
- A **class** is `[`, an optional `^` (negation), one or more **items**, `]`. An item is a
  class character `x`, or a range `x-y` of two class characters. A class character is an
  escape, or any character other than `\`, `]` and `-` (so `[`, `^` after the first
  position, `.`, `*` and so on are literal inside a class; a literal `-` or `]` must be
  escaped). A range matches the characters whose codes lie between the codes of `x` and `y`
  inclusive. A class matches one character that matches one of its items (with `^`, one
  that matches none of them).
- `*`, `+`, `?` apply to the preceding atom: zero or more, one or more, zero or one
  repetitions. Several quantifiers in a row are not allowed (`a**` is an error), and a
  quantifier never applies to an anchor.
- `^` matches only at the start of the subject (position 0), `$` only at its end. Both
  may appear anywhere in the pattern; elsewhere they simply fail (`a^b` never matches).
- `|` is alternation (lowest precedence), concatenation binds tighter, quantifiers
  tightest. An empty branch or an empty group matches the empty string.

## Pattern errors

The pattern is scanned left to right and the first error met is reported, as
`error: column C: MESSAGE`. Outside a class:

| situation | column | message |
|---|---|---|
| `\` is the last character of the pattern | the `\` | `trailing backslash` |
| `\` followed by a non-escapable character | the `\` | `bad escape` |
| a quantifier with no atom right before it: at the start of the pattern, right after `(`, right after the alternation bar, right after another quantifier, or right after `^` or `$` | the quantifier | `nothing to repeat` |
| `)` with no open group | the `)` | `unmatched )` |
| the end of the pattern is reached with groups still open | the innermost (last) unclosed `(` | `unmatched (` |

Inside a class, starting right after `[` (and after `^` if present), repeat:

1. at the end of the pattern: `unterminated class`, column of the `[`;
2. at `]`: if the class has no item yet, `empty class`, column of the `[`; otherwise the
   class ends;
3. read a class character `x`: an unescaped `-` is `bad class` (column of the `-`); a `\`
   follows the two escape rows of the table above;
4. if the next character is `-`, it starts a range: after the `-`, the end of the pattern
   is `unterminated class` (column of the `[`), a `]` is `bad class` (column of the `-`),
   otherwise read a class character `y` as in step 3; if the code of `y` is less than the
   code of `x`, `bad range` (column of the first character of `x`).

So `[a-]` is `bad class` at the `-`, `[a-b-c]` is `bad class` at the second `-`, and
`[z-a]` is `bad range` at the `z`.

## Matching

A match of the pattern in a subject `s` is a pair `start <= end` such that the substring
`s[start:end]` is matched by the whole pattern, with `^` and `$` referring to the
positions in the whole subject. The reported match is the **leftmost-longest** one: the
smallest `start` for which a match exists, then, for that start, the largest `end`. This is
the POSIX rule, not the "first alternative wins" rule of backtracking engines: `/(a|ab)(c|bcd)/`
on `abcd` matches `abcd`, not `abc`. An empty match is a match.

## Output

For each pattern line, in input order:

- print the pattern line itself;
- if the pattern has an error, print its error line; its subjects print nothing;
- otherwise, for each of its subjects, print `start end [text]` where `text` is
  `s[start:end]` (positions counted from 0, `end` exclusive), or `no match`.

Every line ends with `\n`. Exit code: 1 if at least one pattern has an error, else 0.

## Examples

### Example 1

Input:
```
/(a|ab)(c|bcd)/
abcd
xxabcdabcd
/x*/
yyy
yxxx
/[a-c]+\.(d|e)?$/
zz cab.d a.e
xcb.
/^$/

nonempty
/[^ab]b*|a/
aabbb
bxbbbc
```

Output:
```
/(a|ab)(c|bcd)/
0 4 [abcd]
2 6 [abcd]
/x*/
0 0 []
0 0 []
/[a-c]+\.(d|e)?$/
9 12 [a.e]
1 4 [cb.]
/^$/
0 0 []
no match
/[^ab]b*|a/
0 1 [a]
1 5 [xbbb]
```

Exit code: 0

### Example 2

Input:
```
/a(b|c/
abc
/[z-a]/
/a|*b/
/[a-]x/
/a)/
x
/(|a)+b?/
aab
/\d/
/[\]\-^]+/
x-^]]y
```

Output:
```
/a(b|c/
error: column 2: unmatched (
/[z-a]/
error: column 2: bad range
/a|*b/
error: column 3: nothing to repeat
/[a-]x/
error: column 3: bad class
/a)/
error: column 2: unmatched )
/(|a)+b?/
0 3 [aab]
/\d/
error: column 1: bad escape
/[\]\-^]+/
1 5 [-^]]]
```

Exit code: 1
