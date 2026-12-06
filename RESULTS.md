# Results, run v1 (2026-11-20)

Model: Claude Sonnet (the `sonnet` alias of Claude Code 2.1.329) in every
role: writer, planter, reviewer. Compiler: pat at 3dceaec (bin/, pinned);
Rust 1.101 nightly; Python 3.15. 20 tasks × 3 languages. Method: README.md.

## Part 1: writing

| | pat | Python | Rust |
|---|---|---|---|
| passes on the first try | 13/20 | 20/20 | 20/20 |
| compiles on the first try | 14/20 | 20/20 | 20/20 |
| passes within 3 fix rounds | 20/20 | 20/20 | 20/20 |
| mean fix rounds | 0.55 | 0 | 0 |
| cost (USD) | 1.64 | 0.28 | 0.37 |

The tasks do not separate Python from Rust: Sonnet solves all of them on
the first try in both. The pat writer works from the specification alone
(about 50k tokens in its context); every failure is a compile error or a
wrong output its own fix rounds repaired.

### What the pat writers got wrong (10 failed rounds over 7 tasks)

| cause | rounds | tasks |
|---|---|---|
| a mutable call taking an argument that reads the same collection: `st.append(st[len(st) - 1])`, `d.set(k, d.get(k).unwrap() + x)` — "cannot use `st`: it is mutably borrowed" | 3 | 12, 14, 19 |
| `read_line().unwrap_or("")`: `Result` has no `unwrap_or` (`Option` has) | 3 | 06, 12, 19 |
| `extern "C": fn fflush(...)` declared to flush stdout before exiting with a code: "fflush declared with two signatures" | 2 | 06, 15 |
| `' '.join(xs)`: a single-quoted space is a `char`, which has no `join` | 1 | 11 |
| wrong output (task logic, as in any language) | 2 | 02, 12 |

All but the last two are pat-specific, and each points to a change in pat
or in its specification:

1. **Two-phase borrows.** Rust accepts `v.push(v[v.len() - 1])`: the
   arguments are evaluated before the mutable borrow begins. pat rejects
   it, and Python programmers write this pattern constantly.
2. **`Result.unwrap_or(default)`**, as `Option`'s.
3. **A documented stdout flush** (or a documented guarantee that the
   exit code path flushes stdout): two writers reached for C's `fflush`.
4. **`' '.join`**: the char-literal rule meets a Python idiom. A checker
   message that suggests `" ".join` when a `char` receives `join` would
   turn this into a one-round fix.

## Part 2: review

A planter inserted one bug of the task's class into each passing program
(60/60 mutants compile and fail at least one hidden test; cost 3.04 USD).
A reviewer, a fresh session with the task and the numbered program (and,
for pat, the specification), listed the bugs it found, once for the
mutant and once for the clean program.

| | pat | Python | Rust |
|---|---|---|---|
| planted bug found (a reported line within 2 of a changed line) | 20/20 | 19/20 | 19/20 |
| clean program flagged | 1/20 | 0/20 | 0/20 |
| cost (USD), both reviews | 2.65 | 0.50 | 0.58 |

Missed: Python 10-toposort (the reviewer reported nothing), Rust 15-rle
(it reported another line). The one pat false alarm (04-csv-groupby)
claims that `var k = parts[0]` followed by storing `k` in a dict does not
compile, citing the specification's rule on storing a value read from an
element. The compiler accepts it: the specification (ownership.md,
"Storing a value") and the checker disagree, or the specification reads
that way — to check in pat.

At this size and difficulty part 2 does not separate the languages:
Sonnet finds nearly every planted bug in all three. One Python mutant
(08-edit-align) changed 7 lines, a wider target than the others (1–3).

## What this run shows, and what it does not

- pat costs a capable model about one fix round in three on first
  contact, from the specification alone; all of those rounds come from
  four language or documentation gaps listed above, three of which are
  small changes.
- The "built to be reviewed" claim is neither supported nor refuted
  here: the review task is saturated in every language. A discriminating
  test needs harder bugs (classes the type system or the error channels
  catch: an unhandled error path, aliasing, a mutation through a shared
  value), larger programs, a weaker reviewer model, or human reviewers.

Total cost of the run: 9.05 USD (pilot 1.56 USD more).

# Run v2 (2026-11-20): part 1 after the four fixes

Compiler: pat edd3c75 (bin/ and context/pat/ updated): two-phase borrows
for storing mutators, `Result.unwrap_or`, `exit(code)` and the exit
statuses documented, the `char`/`str` method hint, `str` stated `Copy`.
Same tasks, model and harness.

| | pat v1 | pat v2 | Python v2 | Rust v2 |
|---|---|---|---|---|
| passes on the first try | 13/20 | 16/20 | 20/20 | 20/20 |
| compiles on the first try | 14/20 | 17/20 | 20/20 | 20/20 |
| passes within 3 fix rounds | 20/20 | 20/20 | 20/20 | 20/20 |
| mean fix rounds | 0.55 | 0.20 | 0 | 0 |
| cost (USD) | 1.64 | 1.80 | 0.28 | 0.38 |

The fixed causes are gone: no "mutably borrowed" error (v1: 3 rounds),
no `fflush` declared (v1: 2 programs), and three first tries now call
`read_line().unwrap_or("")`, which compiles. The `char` hint turned the
one `' '.join` failure (11-shortest-path) into a one-round fix, as
before (the message now names the remedy).

What remains (4 failed rounds):

| cause | rounds | tasks |
|---|---|---|
| sorting by a tuple key, `sorted(xs, key = lambda p: (-p[0], p[1]))`: "type (int, str) does not satisfy the bound `T: Ord`" — tuples are not `Ord` | 2 | 02, 16 |
| `' '.join` | 1 | 11 |
| wrong output (task logic) | 1 | 12 |

Next fix in pat: tuples ordered lexicographically (`Ord` and `Eq` when
every element is), Python's and Rust's rule; it is the idiom for a
multi-key sort. One run per version: the counts carry sampling noise
(each program is one sample); the disappearance of each fixed error is
the robust part.

Cost of run v2: 2.46 USD.

# Run v3 (2026-11-21): part 1 after format specs and ordered tuples

Compiler: pat 870ada2 (f-string format specs and `format(x, spec)`,
Python's mini-language; tuples `Ord` and `Hash` when their elements are).
pat only (Python and Rust were 20/20 in v1 and v2).

| pat | v1 | v2 | v3 |
|---|---|---|---|
| passes on the first try | 13/20 | 16/20 | 18/20 |
| compiles on the first try | 14/20 | 17/20 | 19/20 |
| mean fix rounds | 0.55 | 0.20 | 0.10 |
| cost (USD) | 1.64 | 1.80 | 2.52 |

Four first tries now use format specs (`{x:.4f}`, `{n:,}`) where v1's
writers wrote their own decimal formatting, and three sort by a tuple
key; both compile.

What remains (2 rounds):

| cause | task |
|---|---|
| `{p.total // 1000}`: pat has no `//` (integer `/` truncates toward zero, C's rule, and `%` takes the dividend's sign) | 09 |
| wrong output (task logic; the same task failed in v1 and v2) | 12 |

`//` is a language decision, not a fix: Python's floor division beside
pat's truncating `%` would break `a == (a // b) * b + a % b`; adopting
Python's pair (`//` and a floored `%`) changes `%`'s meaning. Left for
the designer.

# Correction (2026-11-21): task 12's tests

Task 12's statement promises that every value, intermediate ones
included, fits in a signed 64-bit integer. Its generator kept each
expression within 64 bits, then injected an error (an extra operator, a
`swap`) that changed the values computed before the error: tests 08 and
09 each held a line whose evaluation multiplies past 2^63 before it
reaches a stack underflow (08 line 133: `-149991781140 * 421999640720`).
On those lines Python's integers grow, Rust's release build wraps, and
pat's checked arithmetic stops with "integer overflow" — the correct
behaviour, graded as a failure. Its "fix" rounds switched to wrapping
arithmetic.

`gen.py` now evaluates each line and draws it again when it leaves 64
bits; tests 01–07 are unchanged, 08–10 change, every reference
passes (`tasks/check_refs.sh`). On the corrected tests the first passing
pat program of each run passes unchanged: v1 round 2, v2 round 0, v3
round 0 (all 10/10). Run v3t12 (task 12 again, the three languages):
first try in all three.

Corrected pat figures (the "wrong output" row for task 12 in v1, v2 and
v3 was this test bug):

| pat | v1 | v2 | v3 |
|---|---|---|---|
| passes on the first try | 13/20 | 17/20 | 19/20 |
| compiles on the first try | 14/20 | 17/20 | 19/20 |
| mean fix rounds | 0.50 | 0.15 | 0.05 |

After v3 the one remaining first-try failure is `//` (task 09).

# Contexts (2026-11-21): specification, guide, guide and examples

Compiler: pat 870ada2 (as v3). Tasks: the 20, with task 12 corrected.
The pat writer's context is the only variable (`PAT_CONTEXT`):

- `spec`: the whole specification, `context/pat/` (181 KB, ~50k tokens);
- `guide`: `context/guide/pat-guide.md`, "pat for Python and Rust
  programmers" (26 KB, ~7k tokens): what a Python or Rust programmer
  needs and would get wrong, every code block compiled and run;
- `guide+examples`: the guide and 11 idiomatic programs (47 KB, ~12k
  tokens), none of which solves a study task.

| pat | spec | guide | guide+examples |
|---|---|---|---|
| passes on the first try | 18/20 | 20/20 | 20/20 |
| compiles on the first try | 18/20 | 20/20 | 20/20 |
| mean fix rounds | 0.10 | 0 | 0 |
| cost (USD) | 0.78 | 0.67 | 0.82 |

The spec writer's two failures are compile errors the guide states as
rules: `(nc, cd) = r` (a tuple assigned to existing variables;
"invalid assignment target") in 02, and `best // 3` in 18. With the guide
the writer reaches Python's and Rust's 20/20 at a seventh of the
context. One sample per task: the 2-task gap is within the noise of one
run; the guide removes the errors it names, and costs no accuracy on
these tasks. The v4 tasks are the discriminating test.

The guide's writing found compiler and specification gaps, listed for
pat: `main() -> int throws E` exits 0 whatever it returns (compiled
modes); a try-expression passed directly as an argument yields `none`
(compiled modes); `@staticmethod` panics the compiler; `print(xs.extend(...))`
compiles and fails at run time; `int * float` is accepted while other
int/float mixes are not; `s.split()` without a separator compiles with
an odd result; mutating a list inside `for x in xs` compiles; slices
ignore negative bounds (`s[-3:]` is the whole string); an f-string's
braces cannot hold a `"` or `//`; `(a, b) = t` cannot assign existing
variables.

# Run v4 (2026-11-21): harder tasks

`tasks_v4/`: 20 tasks whose Python references are 103–319 lines (an
interpreter, an assembler and VM, a precedence parser, a JSON
pretty-printer, a spreadsheet with cycles, an order book, an event
simulation, a CSV query engine, big integers, a scheduler, a regex
matcher, a file-system shell, ...). Compiler: pat 870ada2 (as v3). Same
harness; the pat writer once per context, and once as a Claude Code
session with tools and the pat skill (`harness/agent_write.py`,
`skill/pat/`: the guide, the examples and a build–run–compare workflow;
it builds and runs its program on the task's examples, then is graded
once on the hidden tests, with the same fix rounds).

| | pat spec | pat guide | pat guide+examples | pat skill+tools | Python | Rust |
|---|---|---|---|---|---|---|
| passes on the first try | 11/20 | 11/20 | 16/20 | 18/20 | 19/20 | 18/20 |
| compiles on the first try | 13/20 | 11/20 | 18/20 | 19/20 | 20/20 | 19/20 |
| passes within 3 fix rounds | 20/20 | 19/20 | 20/20 | 20/20 | 20/20 | 19/20 |
| mean fix rounds (unsolved = 4) | 0.60 | 0.70 | 0.30 | 0.15 | 0.05 | 0.25 |
| cost (USD) | 7.57 | 7.81 | 4.00 | 5.77 | 1.06 | 2.21 |

The tasks separate the languages again: Python 19, Rust 18. For pat the
context decides: the guide alone does no better than the specification
(11/20), the guide with the 11 example programs reaches 16/20 at half
the cost, and a writer with tools and the skill reaches 18/20 — Rust's
count without tools. The skill session used 9.9 turns on average and
loaded the skill by itself in 16 of 20 tasks. Examples carry what rules
do not: the guide states both causes below, and its writers still made
them; the examples' writers made them half as often.

## What the pat writers got wrong (first tries and fix rounds, all contexts)

| cause | rounds |
|---|---|
| `x = ...` then `x = ...` again: a plain binding is immutable ("cannot assign to immutable binding"); Python's habit | 10 |
| a method taking `var self` called with an argument read from `self`: `self.fail(self.pos, msg)`, `self.eval(self.nodes[i])` ("cannot mutably borrow `self`: it is already borrowed by a call") | 11 |
| `fn` as a variable name (a keyword in pat, for `extern` declarations) | 3 |
| `"` inside an f-string's braces | 1 |
| `pass` as a variable name (a keyword in Python too) | 1 |
| wrong output (task logic) | 6 |

Two point at pat. Arguments of a `var self` method call should be
evaluated before the call borrows `self` (two-phase borrows, which pat
already applies to `append`/`set`): `self.fail(self.pos, msg)` reads an
`int`, a copy, and is safe; passing a non-`Copy` element of `self` is a
real alias and needs a `.clone()` the message can name. And the
immutable-by-default binding is the commonest error of every context:
a language decision (Python reassigns any name) or, at least, a message
that names `var`. `fn` reserved outside `extern` blocks is a trap
Python writers fall into.

# Run v4, part 2 (2026-11-26): review of the harder programs

The review half of run v4: the programs of part 1 that passed — pat's
from the `guide+examples` writer (20), Python's (20) and Rust's (19),
all written without tools — each given one planted bug of the task's
class (`tasks_v4/bugs.json`) by Sonnet, then reviewed by a fresh Sonnet
and a fresh Haiku session, once as the mutant and once clean. The pat
planter and reviewers read what the pat writer read (the guide and the
examples, `PAT_CONTEXT=guide+examples`); the Python and Rust ones,
nothing. Compiler re-pinned at pat 204bb40: 870ada2's programs no longer
read `/dev/stdin` on this macOS (an empty `IoError`; every mutant failed
every test, so a first launch was stopped and its mutants discarded);
the 20 pat solutions pass every hidden test with 204bb40.

Every mutant compiles and fails at least one hidden test (59/59, 1.2
changed lines on average; planting 3.58 USD).

| planted bug found | pat | Python | Rust |
|---|---|---|---|
| Sonnet, by the line rule (within 2 lines) | 19/20 | 18/20 | 16/19 |
| Sonnet, adjudicated | 20/20 | 18/20 | 18/19 |
| Haiku, by the line rule | 18/20 | 19/20 | 16/19 |
| Haiku, adjudicated | 20/20 | 19/20 | 18/19 |
| review cost, Sonnet / Haiku (USD) | 2.78 / 0.43 | 1.35 / 0.26 | 1.61 / 0.32 |

The line rule undercounts a bug that moves a line: in 01-tiny-interp
(pat and Rust) the mutant increments the call depth before the overflow
check instead of after, and both reviewers in both languages describe
exactly that, citing the check's line, 6 to 8 lines from the moved one;
Rust 19's deleted `oe = true` is described at its use, 12 lines below;
Haiku's pat 08 report names the swapped direction order at the loop that
reads it. Adjudicated by reading each miss's report against the diff.
Real misses: Python 12-csv-query (Sonnet reported nothing: a multi-key
sort applied first key first), Python 19-brace-reindent (both: a
statement moved into a nested block), Rust 20-mini-fs (both reported
nothing: a deleted failure flag).

| clean program flagged | pat | Python | Rust |
|---|---|---|---|
| Sonnet | 0/20 | 2/20 | 0/19 |
| Haiku | 1/20 | 2/20 | 0/19 |

The four Python flags are real bugs the hidden tests do not exercise:
`sys.stdin.read()` translates `\r` into a newline where three tasks make
`\r` an unexpected character (03, 04, 01), and `line.split()` splits a
`write` word on a tab the task keeps (20). The pat flag is a misreading:
Haiku claims a dict declared without `var` is mutated, on the line that
declares it `var index: dict[(str, int), int] = {}`.

What this round shows:

- At 100–320 lines, one-line bugs are still found nearly always, in
  every language, by both models: the review task does not separate the
  languages at this bug size either. Haiku does as well as Sonnet at a
  sixth of the cost.
- pat programs are reviewed as reliably as Python and Rust ones by
  models that met pat only through a 12k-token guide: 20/20 for both
  reviewers, against 18–19 (Python) and 18/19 (Rust). The differences
  are one or two tasks, within one sample's noise.
- Python's text-mode input and whitespace `split()` produced latent
  bugs in three of its twenty clean programs, which reviewers found and
  the tests did not; pat's and Rust's clean programs had none. pat reads
  bytes as written (no newline translation) and `split` takes its
  separator — a design point the study can test directly with tasks
  whose inputs hold `\r` and tabs.
- A discriminating test of review still needs harder bugs: the classes
  pat's design targets (an unhandled error path, aliasing through a
  shared value, a mutation the type system forbids), multi-site bugs,
  or human reviewers.

Cost of this part: 10.33 USD (and 1.21 USD for the stopped launch).
