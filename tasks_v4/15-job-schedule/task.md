# 15 — Job scheduling

Jobs with durations depend on other jobs. Validate the dependency graph, compute the
critical path, then simulate a schedule on a fixed number of workers.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
- Lines are numbered from 1. Tokens are separated by one or more spaces; leading and
  trailing spaces are allowed. A line with no token is ignored (it keeps its number).
- Line 1 is the header: exactly the two tokens `workers K`, K being 1 to 3 decimal digits
  with a value ≥ 1 (leading zeros allowed).
- Every following non-empty line is a job: `NAME DURATION DEP1 DEP2 ...` (zero or more
  DEPs). NAME and every DEP are one or more characters from `A-Z a-z 0-9 _`; DURATION is
  1 to 9 decimal digits with a value ≥ 1 (leading zeros allowed). The job NAME
  **depends on** each DEP: it can start only once every DEP has finished.
- Names are case-sensitive and are compared in ASCII order (`B` < `a`, `a1` < `a_` < `ab`)
  wherever this statement says "smallest".

## Validation

The checks below are made in this order; the first failure is the only output, as
`error: <message>`, and the exit code is 2.

1. Line 1 (also when the input is empty) is not a valid header → `line 1: bad header`.
2. Job lines are examined in input order; for each, first: it does not match the job
   grammar → `line N: bad job`; then: its NAME is the NAME of an earlier job line →
   `line N: duplicate job NAME`. The first failing line is reported.
3. There is no job line → `no jobs`.
4. Job lines are examined again in input order, and on each line its DEPs from left to
   right; for each DEP, first: DEP equals the line's NAME → `line N: self dependency NAME`;
   then: DEP is not the NAME of any job line (before or after this line) →
   `line N: unknown dependency DEP`; then: the same DEP already appears earlier on the
   line → `line N: repeated dependency DEP`. The first failing DEP is reported.
5. The jobs contain a dependency cycle: a sequence of jobs j1, j2, …, jm, j1 (m ≥ 2, the
   jm distinct) where each job depends on the next one. Let s be the smallest name among
   all jobs that lie on at least one cycle. Among all the cycles through s, written as
   name sequences `s, j2, …, jm, s` starting and ending at s, report the smallest one,
   comparing sequences name by name (the first differing name decides). The message is
   `cycle s -> j2 -> ... -> jm -> s`.

## Critical path

With unlimited workers, each job starts as soon as all its dependencies have finished:

- ES (earliest start) of a job is 0 if it has no dependency, otherwise the largest EF of
  its dependencies; EF (earliest finish) = ES + DURATION.
- L, the length of the project, is the largest EF.
- LF (latest finish) of a job is L if no job depends on it, otherwise the smallest
  value of LF(X) − DURATION(X) over the jobs X that depend on it. Slack = LF − EF.
- A **critical path** is a sequence of jobs in which each job (after the first) depends
  on the one before it, and whose durations sum to L. When several exist, report the
  smallest sequence, comparing name by name.

## Schedule

K workers, numbered 1 to K, execute the jobs. A job is **ready** when all its
dependencies have finished. The **priority** of a job is its DURATION plus the largest
priority among the jobs that depend on it (plus 0 if none depend on it).

Time starts at 0. At each instant t considered — 0, then every instant at which a running
job finishes:

1. every job finishing at t finishes: its worker becomes free and the jobs depending on it
   may become ready;
2. then, while at least one worker is free and at least one ready job is not started: the
   ready job with the highest priority (equal priorities: smallest name) starts at t on
   the lowest-numbered free worker, and runs until t + DURATION.

## Output

```
critical L
path J1 -> J2 -> ... -> Jm
```

then one line `job NAME es ES ef EF slack S` per job, sorted by name; then a line
`schedule` and one line `NAME START END WORKER` per job, sorted by START and, for equal
starts, by worker number; then `makespan M` (the latest END) and one line
`worker W busy B` per worker in increasing W (B: the sum of the durations of its jobs).
A one-job path is written as just its name.

Numbers are printed in decimal without leading zeros. Every output line ends with `\n`.
Exit code 0 (2 for a validation error).

## Examples

### Example 1

Input:
```
workers 2
e 4 c d
a 3
b 3

c 2 a
  d  2 b
g 1
h 005
```

Output:
```
critical 9
path a -> c -> e
job a es 0 ef 3 slack 0
job b es 0 ef 3 slack 0
job c es 3 ef 5 slack 0
job d es 3 ef 5 slack 0
job e es 5 ef 9 slack 0
job g es 0 ef 1 slack 8
job h es 0 ef 5 slack 4
schedule
a 0 3 1
b 0 3 2
c 3 5 1
d 3 5 2
h 5 10 1
e 5 9 2
g 9 10 2
makespan 10
worker 1 busy 10
worker 2 busy 10
```

Exit code: 0

### Example 2

Input:
```
workers 1
d 1 a
a 2 c b
c 1 a
b 3 d
A9 1 a
y 1 x
x 1 y
```

Output:
```
error: cycle a -> b -> d -> a
```

Exit code: 2
