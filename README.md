# patreview

Is pat easier to write and to review than Python and Rust? The same small
programming tasks, written and reviewed by an LLM in the three languages.
Results: RESULTS.md.

## Tasks

`tasks/NN-name/`: `task.md` (the statement: stdin to stdout, exact output
format, two examples), `ref.py` (the reference solution), `gen.py` (writes
the 10 hidden tests: `tests/NN.in`, `.out`, `.code`). `tasks/check_refs.sh`
checks every reference against the examples and the tests.
`tasks/bugs.json`: each task's bug class for part 2.

Graded: stdout (line ends' trailing spaces and the final newline
normalized) and the exit code; stderr is not graded. 10 s per test.

## Part 1: writing (`harness/write.py`)

The writer (a fresh `claude -p` session, no tools, no user instructions)
gets the task and replies with a program. It cannot run code. The pat
writer also gets pat's specification (`context/pat/`, spec/*.md of the
pinned compiler); the Python and Rust writers get nothing more: they know
their languages. After a failing round the writer gets the compiler's
output or the first failing hidden test, up to 3 fix rounds.

    python3 harness/write.py <run> sonnet pat,python,rust all 6

## Part 2: review (`harness/review.py`)

`plant`: in each program that passed in part 1, a planter inserts one bug
of the task's class (the same class in every language; it must compile
and fail a hidden test). `review`: a fresh reviewer gets the task and the
numbered program (pat's specification for pat) and lists correctness
bugs as JSON, once for the mutant, once for the clean program.

    python3 harness/review.py plant  <run> sonnet pat,python,rust 6
    python3 harness/review.py review <run> sonnet pat,python,rust 6
    python3 harness/summary.py <run>:pat,python,rust --models sonnet,haiku

`TASKS` and `PAT_CONTEXT` apply as for part 1 (the pat planter and
reviewer read the writer's context); a reviewer model other than sonnet
keeps its reviews beside sonnet's. `run_r2.sh` is run v4's part 2.

## Pinned tools

`bin/`: patc, pat, patfmt, pinned (bin/README says at which commit and how
to get them). Everything a run produces is under `runs/<run>/<lang>/<task>/`
(each round's reply, program and evaluation; `bug/`: the mutant, the
planter's tries, the reviews). Compiler outputs (`.ll`, `.o`, the built
programs) are not kept: the pinned compiler rebuilds them.

## A snapshot of pat in November 2026

The runs date from 2026-11-20 to 2026-11-26 and use pat as it was then
(from 0.1 to 0.4, before the public repository). `context/` (the
specification and the guide the pat writers read) and `skill/` describe
that pat; the language has changed since (see
https://github.com/pat-language/pat). The findings that led to changes in
pat are in RESULTS.md, with the pat commits that made them; those commit
ids belong to pat's development history before the public repository.

## Licence

MIT OR Apache-2.0, at your option (LICENSE-MIT, LICENSE-APACHE).
