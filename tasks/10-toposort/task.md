# 10 — Lexicographically smallest topological order

Read a directed graph of named nodes and print the lexicographically smallest
topological order, or report a cycle.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
- Lines are numbered from 1. Tokens on a line are separated by one or more spaces.
- A line with no token (empty or only spaces) is ignored.
- A line with one token `X` declares node `X`.
- A line with two tokens `X Y` declares nodes `X` and `Y` and the edge X → Y
  ("X must come before Y"). The same edge may appear several times; `X X` is a self-loop.
- Node names consist of `A-Z a-z 0-9 _` only.
- A line with three or more tokens is invalid.

## Output

1. If any line is invalid: print `invalid line N` for the **first** invalid line N, print nothing
   else, and exit with code 2.
2. Otherwise, if the graph has a cycle (a self-loop counts), print `cycle` and exit with code 1.
3. Otherwise print every node exactly once, one per line, in the topological order (each
   edge X → Y has X before Y) that is lexicographically smallest: at each step, output
   the smallest node, by plain ASCII string comparison, among the nodes all of whose
   predecessors have already been output. Exit with code 0.

ASCII comparison means byte by byte: digits < uppercase < `_` < lowercase, and a
proper prefix sorts first (`a` < `a1` < `ab` < `b`).

Empty input (or only empty lines) prints nothing and exits 0. Every output line ends with `\n`.

## Examples

### Example 1

Input:
```
shirt tie
tie jacket
trousers shoes
socks shoes
belt jacket
trousers belt
shirt belt
watch
```

Output:
```
shirt
socks
tie
trousers
belt
jacket
shoes
watch
```

Exit code: 0

### Example 2

Input:
```
a b
b c
d
c a
```

Output:
```
cycle
```

Exit code: 1
