# 16 — Connected components

Find the connected components of an undirected graph and print their sizes.

## Input

- Lines are terminated by `\n`; the input ends with `\n`. ASCII only.
- The first line is `n`, the number of vertices, numbered 1..n (`1 <= n <= 200000`).
- Every following line is an undirected edge `u v` (two integers separated by one space,
  `1 <= u, v <= n`). Self-loops and repeated edges may occur. There may be no edge at all.

## Output

- First line: the number of connected components K. An isolated vertex is a component of size 1.
- Then K lines, one per component, `size<TAB>min`, where `size` is the number of vertices of the
  component and `min` its smallest vertex number. Sort by size descending, then by `min` ascending.

Every output line ends with `\n`. Exit code 0.

## Examples

### Example 1

Input:
```
6
1 2
2 3
5 4
```

Output:
```
3
3	1
2	4
1	6
```

Exit code: 0

### Example 2

Input:
```
8
8 7
3 3
6 7
2 4
4 2
```

Output:
```
5
3	6
2	2
1	1
1	3
1	5
```

Exit code: 0
