# 11 — Shortest paths with a canonical path

Answer shortest-path queries on a weighted directed graph, printing the distance and
one shortest path chosen by a fixed rule.

## Input

All tokens are separated by single spaces, lines are terminated by `\n`, ASCII only.

- Line 1: `n m` — the number of vertices (numbered 1..n) and of edges. `1 <= n <= 20000`, `0 <= m <= 100000`.
- Next m lines: `u v w` — a directed edge u → v of weight w, with `1 <= u, v <= n` and
  `1 <= w <= 1000000`. Parallel edges and self-loops may occur.
- Next line: `q` — the number of queries, `q >= 1` (at most 10 in the larger tests).
- Next q lines: `s t` — a query from s to t, `1 <= s, t <= n`.

## Output

One line per query, in order:

- If t is not reachable from s: `unreachable`.
- Otherwise: `d<TAB>v1 v2 ... vk`, where `d` is the length of a shortest path from s to t
  and `v1 = s, ..., vk = t` are the vertices of the path, separated by single spaces.
  When `s == t` the line is `0<TAB>s`.

Several shortest paths may exist. Print the one whose vertex sequence is
lexicographically smallest, comparing vertices as integers, position by position
(first the second vertex, then the third, …). Equivalently: from s, repeatedly move to the
smallest-numbered vertex that is the head of an edge lying on some shortest path to t from
the current vertex.

Every output line ends with `\n`. Exit code 0.

## Examples

### Example 1

Input:
```
5 6
1 2 1
1 3 1
2 4 1
3 4 1
4 5 2
3 5 4
3
1 5
5 1
2 2
```

Output:
```
4	1 2 4 5
unreachable
0	2
```

Exit code: 0

### Example 2

Input:
```
6 7
1 5 2
5 6 2
1 3 1
3 6 3
1 2 4
2 6 1
6 6 1
2
1 6
3 6
```

Output:
```
4	1 3 6
3	3 6
```

Exit code: 0
