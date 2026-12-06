---
name: pat
description: Write, build, test and fix programs in the pat language (.pat files, pat.toml projects, patc/pat commands). Use whenever the task involves pat code.
---

# Writing pat

pat reads like Python and checks like Rust. Read `guide.md` (next to this
file) before writing pat: it lists what a Python or Rust programmer needs
and would get wrong. `examples/*.pat` are idiomatic programs, each with an
input (`.in`) and its output (`.out`).

## Workflow

1. Read `guide.md`, then the example closest to the task.
2. Write the program in one `.pat` file.
3. Build: `patc prog.pat -o prog --release`. Read every error: the
   checker names the line and, often, the fix. Fix and rebuild until it
   builds without warnings. (`pat run prog.pat < input` builds and runs in
   one step.)
4. Run it on every example the task gives, and compare byte for byte:
   `./prog < ex1.in > out1.txt; diff out1.txt ex1.out; echo "exit $?"`.
   Check the exit code too.
5. Write a few inputs of your own for the edge cases the statement names
   (empty input, errors, limits) and check the outputs by reasoning.
6. In a project (`pat.toml`), `pat build`, `pat test` and `pat fmt` work
   on the whole package.

## The rules that cost the most rounds

- Every function, class, method and module needs a docstring.
- `'x'` is a `char`; strings use double quotes: `" ".join(xs)`.
- No `//`: integer `/` truncates toward zero, `%` takes the dividend's sign.
- `d.get(k)`, `s.parse_int()`, `xs.pop()` return `Option`.
- Storing a list, dict, tuple or object moves it: `move x` or `x.clone()`.
- Exit with a status: `exit(code)`.
- Slices take no negative bounds: `s[len(s) - 3:]`.
