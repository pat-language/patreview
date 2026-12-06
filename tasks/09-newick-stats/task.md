# 09 — Newick tree statistics

Parse one Newick tree per line and print its statistics, or `error` when the line is
not a valid tree.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
Empty lines are ignored (they produce no output). Every other line must be one tree
following this grammar exactly, with nothing else on the line (no whitespace anywhere):

```
tree     := subtree ';'
subtree  := '(' subtree ( ',' subtree )* ')' name length?
          | name length?
name     := [A-Za-z0-9_]*            (possibly empty)
length   := ':' digits ( '.' digits )?
digits   := [0-9]+                   (one or more)
```

A subtree written with parentheses is an **internal node** whose children are the
subtrees between the parentheses; the other form is a **leaf**. Because a name may be
empty, `(,);` is a root with two leaves and `();` is a root with one leaf. A line
that does not match the grammar — for example `(A,B)`, `(A,B);x`, `(A:,B);`,
`(A:.5,B);`, `(A:1.,B);`, `((A,B);`, `(A B);` — is invalid.

In the tests, branch lengths have at most 3 digits after the point and nesting depth
is at most 300.

## Output

For each non-empty line, one output line, in input order:

```
leaves=L internal=I depth=D length=X
```

- `L` — number of leaves.
- `I` — number of internal nodes (the root counts if it is internal).
- `D` — the largest number of edges on a path from the root to a leaf (a tree that is a
  single leaf has depth 0).
- `X` — the sum of all branch lengths present in the tree, including one written on the
  root; a missing length counts as 0. Printed rounded to 4 decimals with exactly 4 digits after the point.

For an invalid line, print `error` instead. Every output line ends with `\n`. Exit code 0.

## Examples

### Example 1

Input:
```
((A:0.1,B:0.2)AB:0.3,C:1.5);
A;
```

Output:
```
leaves=3 internal=2 depth=2 length=2.1000
leaves=1 internal=0 depth=0 length=0.0000
```

Exit code: 0

### Example 2

Input:
```
(,(,(x:2,y:3)));

(A:1,B:2)root:0.25;
(A:1,B:2)
((A,B);
(A:.5,B);
();
```

Output:
```
leaves=4 internal=3 depth=3 length=5.0000
leaves=2 internal=1 depth=1 length=3.2500
error
error
error
leaves=1 internal=1 depth=1 length=0.0000
```

Exit code: 0
