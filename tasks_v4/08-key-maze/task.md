# 08 — Maze with keys, doors and teleporters

For each maze of the input, find a shortest walk from the start to the goal, where doors open
only once their key has been picked up and teleporters move you instantly to their twin cell.
Among the shortest walks, print the one whose move string is the smallest.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.

A **maze** is a maximal group of consecutive non-empty lines. Empty lines (lines with no
character at all) separate mazes; any number of them may appear between, before or after
mazes. A line holding only spaces is not empty: it belongs to a maze. Mazes are numbered from
1 in input order. Each line of a maze is one row; rows and columns are numbered from 1, rows
top to bottom, columns left to right.

## Cells

| character | cell |
|---|---|
| `#` | wall: never entered |
| `.` | floor |
| `S` | the start (a floor cell) |
| `G` | the goal |
| `a` to `f` | a key (a floor cell); entering it picks up that key |
| `A` to `F` | a door: it can be entered only while holding the key of the same letter in lowercase |
| `0` to `9` | a teleporter |

A key or door letter may appear any number of times, including a door whose key appears
nowhere (that door can never be entered). Keys are never lost: once picked up, a key is held
for the rest of the walk, and entering the same key cell again changes nothing.

## Moves

A walk starts on `S` holding no key. Each step is one move: `D` (down: row + 1), `L` (left:
column − 1), `R` (right: column + 1) or `U` (up: row − 1). A move is possible when the target
cell is inside the grid (the grid edge is not a wall, but nothing lies beyond it), is not a
wall, and is not a door whose key is not held. Then:

- entering a key picks it up;
- entering a teleporter places you at once on the other cell carrying the same digit; this
  counts as the same single step. Arriving on a teleporter this way does not teleport again;
  a later move that enters a teleporter (including the twin of the one you arrived from)
  teleports again;
- entering `G` ends the walk.

Every other cell, `S` included, may be entered any number of times.

## Validation

A maze is checked before it is solved, in this order; the first failing check gives the
maze's output line, and the maze is not solved:

1. All rows have the same length, else `ragged rows`.
2. Every character is one of the cells above, else `bad character at row R, column C`, for
   the first offending character in reading order (rows top to bottom, each row left to right).
3. `S` appears exactly once, else `expected one S, found K` (K is its number of occurrences).
4. `G` appears exactly once, else `expected one G, found K`.
5. Each digit appears either 0 or 2 times, else `teleport D appears K times` for the smallest
   such digit D (`teleport 1 appears 1 times` — the word `times` is used for every K).

## Output

One line per maze, in input order, each starting with `maze N: ` followed by:

- the validation message if a check failed;
- `no path` if no walk reaches `G`;
- otherwise `L M`, where L is the minimal number of steps and M is the string of L move
  letters of a walk with that many steps; among all such walks, M is the smallest string in
  ASCII order (`D` < `L` < `R` < `U`), compared character by character.

An input with no maze prints nothing. Every output line ends with `\n`. Exit code: 1 if at
least one maze failed validation, otherwise 0 (`no path` is not a failure).

Grids have at most 60 rows and 60 columns.

## Examples

### Example 1

Input:
```
S.a
#A#
G..

S1#
##.
1.G

Sb#
B##
..G

SA.G

S..
...
..G

c.S#
#C##
..G.
```

Output:
```
maze 1: 6 RRLDDL
maze 2: 3 RRR
maze 3: 6 RLDDRR
maze 4: no path
maze 5: 4 DDRR
maze 6: 6 LLRDDR
```

Exit code: 0

### Example 2

Input:
```
S..
..
..G



S.G
.x.

S#G
S..

a#S
Ga1

S 1
.G.

S2.
##2
G..

Sa.
###
B.G
```

Output:
```
maze 1: ragged rows
maze 2: bad character at row 2, column 2
maze 3: expected one S, found 2
maze 4: teleport 1 appears 1 times
maze 5: bad character at row 1, column 2
maze 6: 4 RDLL
maze 7: no path
```

Exit code: 1
