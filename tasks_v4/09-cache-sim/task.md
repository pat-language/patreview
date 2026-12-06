# 09 — Size-aware cache simulator

Simulate a cache whose capacity is counted in bytes, under one of three eviction policies,
and report every hit, miss and eviction.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
- Lines are numbered from 1. Tokens are separated by one or more spaces; leading and
  trailing spaces are allowed.
- A **key** is one or more characters from `A-Z a-z 0-9 _` (case-sensitive: `a` and `A`
  are different keys).
- A **number** is 1 to 9 decimal digits (leading zeros allowed: `007` is 7).
- Line 1 is the header: exactly the three tokens `cache POLICY CAPACITY`, where POLICY is
  `LRU`, `LFU` or `FIFO` and CAPACITY is a number ≥ 1. If the input is empty or line 1 is
  not such a header, the only output is `error: bad header` and the exit code is 2.
- Every following line is a command. A line with no token is ignored.

## Entries

The cache holds entries, each with a key (unique in the cache) and a size. Every entry also
records three values, whatever the policy:

- **inserted**: the line number of the `PUT` that created it;
- **last use**: the line number of the last command that used it;
- **uses**: the number of times it was used.

Creating an entry is its first use (uses = 1, last use = inserted = that line). A `GET` hit
and a `PUT` on an existing key each count as one more use (uses + 1, last use = that line);
they never change **inserted**. When an entry leaves the cache (eviction, `DEL`, rejection)
its values are forgotten: a later `PUT` of the same key creates a fresh entry.

The **eviction order** ranks the entries; the entry ranked first is the next to be evicted:

- `LRU`: by last use, smallest first;
- `LFU`: by uses, smallest first; equal uses by last use, smallest first;
- `FIFO`: by inserted, smallest first.

**Used bytes** is the sum of the sizes of the entries in the cache.

## Commands

Commands are case-sensitive.

| command | effect and output |
|---|---|
| `GET KEY` | if KEY is in the cache: a use, output `hit KEY`; otherwise output `miss KEY` (nothing is inserted) |
| `PUT KEY SIZE` | SIZE is a number ≥ 1; see below |
| `DEL KEY` | if KEY is in the cache: remove it, output `deleted KEY`; otherwise output `absent KEY` |
| `RESIZE CAPACITY` | CAPACITY is a number ≥ 1; set the capacity, then evict while used bytes > capacity; output `capacity CAPACITY` after the evictions' lines |
| `STATS` | output `stats hits H misses M evictions E items N bytes B` (the counters so far, the number of entries and the used bytes) |

`PUT KEY SIZE`:

1. If SIZE is greater than the current capacity: output `reject KEY`. If KEY is in the cache,
   that entry is removed (this is not an eviction). Nothing else happens.
2. Otherwise, if KEY is in the cache, its size becomes SIZE and this is a use; the final
   line is `updated KEY`. If KEY is not in the cache, a new entry is created; the final line
   is `stored KEY`.
3. Then, while used bytes > capacity, the entry ranked first in the eviction order
   **among the entries other than KEY** is evicted. KEY's own entry is never evicted by
   its own `PUT` (even when it is ranked first).

Each eviction outputs `evict K` (K the evicted key), in eviction sequence, before the
command's final line (`stored`, `updated` or `capacity`). A `RESIZE` may evict any entry.

A line whose first token is not one of these five commands, or with the wrong number of
tokens, or with an invalid key or number, outputs `line N: bad command` and has no effect.

## Output

The command lines, in input order. Then a line `---` and the final statistics:

```
hits H
misses M
evictions E
bytes B of C
hit ratio R
```

- H and M count the `GET` hits and misses, E the evictions; B is the used bytes and C the
  current capacity.
- R is H × 100 / (H + M) followed by `%`, rounded half away from zero to exactly 2 digits
  after the point, computed exactly with integers (`66.67%`, `100.00%`, `0.00%`); R is `-`
  if there was no `GET`.

Then one line `KEY SIZE USES` per entry still in the cache, in eviction order (the next
entry to be evicted first).

Numbers (including the capacity printed by `RESIZE`) are printed in decimal without leading
zeros. Every output line ends with `\n`. Exit code: 1 if at least one line was a bad command,
0 otherwise (2 for a bad header).

## Examples

### Example 1

Input:
```
cache LFU 10
PUT a 4
PUT b 3
GET a
PUT c 3
GET c
GET c
PUT d 2
GET b
PUT a 6
STATS
GET b
```

Output:
```
stored a
stored b
hit a
stored c
hit c
hit c
evict b
stored d
miss b
evict d
updated a
stats hits 3 misses 1 evictions 2 items 2 bytes 9
miss b
---
hits 3
misses 2
evictions 2
bytes 9 of 10
hit ratio 60.00%
c 3 3
a 6 3
```

Exit code: 0

### Example 2

Input:
```
cache FIFO 8
PUT x 3
PUT y 3
put z 1
PUT x 4
PUT x 6
PUT z 2
GET x
PUT y 9
PUT z 9

RESIZE 3
GET z
DEL q
PUT x 0
  PUT  w 2
PUT q 1
GET w
STATS extra
```

Output:
```
stored x
stored y
line 4: bad command
updated x
evict y
updated x
stored z
hit x
reject y
reject z
evict x
capacity 3
miss z
absent q
line 15: bad command
stored w
stored q
hit w
line 19: bad command
---
hits 2
misses 1
evictions 2
bytes 3 of 3
hit ratio 66.67%
w 2 2
q 1 1
```

Exit code: 1
