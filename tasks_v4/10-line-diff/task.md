# 10 — Minimal line diff in unified format

Compare pairs of text files line by line and print, for each pair, a minimal edit script
as unified-diff hunks.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only. Lines
are numbered from 1. The input is a sequence of zero or more **cases**. Each case is:

- a **header** line `n m c mode`: four fields separated by single spaces, with no other
  space. `n` and `m` are each one or more decimal digits (leading zeros allowed), `c` is
  exactly one digit (`0` to `9`), `mode` is `exact` or `squash`;
- then `n` lines: file A, line 1 to `n`;
- then `m` lines: file B, line 1 to `m`.

File lines consist of printable characters (codes 32 to 126), may be empty and may begin
with spaces, and never end with a space. A file line may look like a header; it is still a
file line. In the tests `n` and `m` are at most 700.

Cases are read one after the other. If a line where a header is expected is not a valid
header, print `error: line L: bad header` (L is that line's number) and stop. If a header
announces more lines than remain in the input, print `error: line L: unexpected end of
input`, where L is the number of lines of the input plus 1, and stop. Everything printed for
the earlier cases stays printed.

## Edit script

Two lines are **equal** when their texts are identical (mode `exact`), or identical after
replacing every maximal run of spaces by a single space (mode `squash`: `"a  b"` and
`"a b"` are equal, `"  x"` and `" x"` are equal, `"x"` and `" x"` are not).

An **edit script** turns A into B by reading both files from the start with three
operations: **keep** (the current lines of A and B are equal: advance in both),
**delete** (advance in A), **insert** (advance in B), until both files are consumed. Its
cost is the number of deletes plus inserts. The script used is, among the scripts of
minimum cost, the one that is smallest when read as a sequence of operations compared
lexicographically with keep < delete < insert. (So in each run of changes, deletes come
before inserts; this is a property of the definition, not an extra rule.)

## Hunks

A **change** is a delete or an insert. Changes are grouped: two consecutive changes of the
script that are separated by at most `2c` keeps belong to the same group. A **hunk** is a
group extended with up to `c` keeps before its first change and up to `c` keeps after its
last change (fewer where the script starts or ends). So two hunks never overlap nor touch.

A hunk is printed as a header `@@ -RA +RB @@` followed by one line per operation in script
order: a space then the A line for a keep (printing A's text, which in mode `squash` may
differ from B's), `-` then the A line for a delete, `+` then the B line for an insert.

`RA` describes the A lines covered by the hunk (its keeps and deletes); with `len` their
number and `first` the number of the first of them:

- `len` = 1: `first` (no length);
- `len` ≥ 2: `first,len`;
- `len` = 0: `p,0`, where `p` is the number of A lines that come before the hunk's
  position in A (the number of the line after which the change happens, `0` at the start
  of the file).

`RB` is defined in the same way from the B lines covered by the hunk (its keeps and
inserts).

## Output

For each case, in order: its hunks in script order, then a summary line
`D deleted, I inserted, K kept` (counts of the whole script). A case whose script has no
change has no hunk, only the summary line. Every line ends with `\n` (a kept empty line is printed as a single
space).

Exit code: 2 if an error was printed; otherwise 1 if at least one case has a change;
otherwise 0 (including for an empty input).

## Examples

### Example 1

Input:
```
9 8 1 exact
a
b
c
d
e
f
g
h
i
a
c
d
x
e
f
g
i
0 2 3 exact
first
second
2 2 3 squash
int  x = 1;
  return x;
int x = 1;
 return  x;
```

Output:
```
@@ -1,5 +1,5 @@
 a
-b
 c
 d
+x
 e
@@ -7,3 +7,2 @@
 g
-h
 i
2 deleted, 1 inserted, 7 kept
@@ -0,0 +1,2 @@
+first
+second
0 deleted, 2 inserted, 0 kept
0 deleted, 0 inserted, 2 kept
```

Exit code: 1

### Example 2

Input:
```
5 5 0 exact
x
y
x
y
z
y
x
y
x

3 3 2 exact
p
q
r
p
q
r
3 1 2 exact
a
```

Output:
```
@@ -1 +0,0 @@
-x
@@ -5 +4,2 @@
-z
+x
+
2 deleted, 2 inserted, 3 kept
0 deleted, 0 inserted, 3 kept
error: line 21: unexpected end of input
```

Exit code: 2
