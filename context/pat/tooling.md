# pat tooling — projects, the build tool, the formatter, the editor

## Projects

A project is a directory with a `pat.toml` manifest, in the standard
layout `pat new` scaffolds:

```
demo/
  pat.toml            # the manifest
  src/                # the package: src/main.pat is the entry, the modules
  tests/              # a mini-project of its own, depending on ../src
  .gitignore          # target/, build/
```

```toml
[package]
name = "demo"
entry = "src/main.pat"      # default: main.pat, relative to the manifest
description = "..."

[pat]
commit = "ffdacff..."       # the pat commit the project is built with

[dependencies]
geo = { path = "../geo/src" }   # a directory (a project or a bare directory of modules)
```

- `import geo.vectors` in the project resolves to `<geo>/vectors.pat`;
  deeper paths map to directories (`geo.shapes.circle` →
  `<geo>/shapes/circle.pat`). Inside `<geo>`, the modules import each
  other from `<geo>` (`import vectors`), and `geo.vectors` and the bare
  `vectors` are one module. A dependency's own `pat.toml` brings its
  dependencies along (transitively); one name bound to two different
  directories is an error.
- Only path dependencies in v1: no registry, no versions, no lock file.
- The tools find the project from the file they are given: the nearest
  `pat.toml` in the file's directory or above (so `patc file.pat` and
  `pat run file.pat` resolve dependency imports inside a project too,
  and the language server as well). `tests/` holds its own `pat.toml`
  (`<name>_tests` depending on `<name> = { path = "../src" }`), so test
  files import the package as `from <name>.<module> import ...` — the
  same import a downstream program writes.
- `[pat] commit` records the pat commit the project was last built and
  checked with (the old `PAT_COMMIT` file, now built into the manifest).
  Every project command warns when the running `pat` was built from a
  different commit (the pin may be a short hash).
- A `[build]` section carries the project's compile options, so a plain
  `pat build` (or `patc <file>` inside the project) builds it right;
  CLI flags override the manifest:

  ```toml
  [build]
  release = "true"              # the default profile is release
  no_overflow_checks = "true"   # int arithmetic wraps at 64 bits
  link = ["m", "z"]             # extern C libraries (patc --link / pat run --link)
  target = "wasm"               # wasm32-wasip1 (default: the host)
  lib = "true"                  # a cdylib/staticlib (patc --lib)
  pymodule = "true"             # a CPython extension module
  cflags = "-g -O1"             # extra C compiler/linker flags (like PAT_CFLAGS)
  ```

  `pat run` honors the `no_overflow_checks` and `link` entries too (the
  overflow flag is read while the MIR is lowered; the libraries are
  loaded before the program runs).
- A `[native]` section gives a package a library of its own in Rust,
  whose C functions the package's `extern "C"` blocks declare (patui's
  egui shim):

  ```toml
  [native]
  crate = "native"              # the crate's directory (its Cargo.toml)
  lib = "geo_native"            # its [lib] name
  frameworks = ["AppKit"]       # macOS frameworks its static library needs
  libs = ["objc"]               # system libraries it needs
  ```

  The crate sets `crate-type = ["staticlib", "cdylib"]`. Every program
  of a project that has the package among its dependencies (or is the
  package) builds the crate with `cargo build --release` first (cargo's
  own check: quick when nothing changed); `patc` and `pat build` link
  the static library with its frameworks and libraries, `pat run` and
  `pat test` load the shared one.

## The `pat` command

```
pat new <name>          scaffold <name>/ (pat.toml, src/main.pat, tests/, .gitignore)
pat run [args]          run the project's entry (compiled in memory)
pat run file.pat [args] run a file (compiled in memory)
pat run --interp ...    interpret instead (the reference semantics)
pat run --link <lib> ... load a shared library for `extern "C"` functions
pat build [--release]   compile the project to target/debug/<name> (or target/release/)
pat check               load, lint, link and check every module of the project
pat fmt                 format every .pat file of the project in place
pat test [--interp] [files]  run the test functions of the project's
                        files (or of the given files)
pat [repl]              the REPL: each snippet compiled in memory and run
                        against the session (globals, functions, classes
                        persist; a redefinition replaces; a panic is
                        reported and the session goes on). The first
                        snippet compiles the runtime library (about 2 s);
                        each later one compiles only its own code and
                        what a redefinition changes, and imports the rest
                        (milliseconds). Ctrl-C while a snippet runs
                        stops it (a panic, `interrupted`): its functions
                        check for an interrupt at their entry and on each
                        loop's back edge. PAT_TIME=1 prints each snippet's
                        phase times, PAT_TIME=funcs the functions compiled
pat repl --interp       the REPL on the interpreter
```

`pat run` checks the program, compiles it in memory with the
Cranelift backend and runs it in the `pat` process, against the C
runtime linked into `pat` at build time: no object files, no C
compiler at run time. `pat run --interp` interprets the program's MIR
instead: the reference semantics, the one implementation that does
not share the C runtime with the compiled modes (the four-mode sweep
compares them against it).

`pat test` runs every module-level function whose name starts with
`test_` in each file it is given, or in every file of the project when
none is named. A test function takes no parameters (value and type
parameters included) and is not `async`; it may declare `throws`. Each
test runs in a process of its own with the test function as the
program's entry, its file and imports otherwise loaded as for `pat run`
(a file's own `main` is set aside). A test passes when it returns; a
failed `assert`, a panic, an error escaping it, or a crash fails it, and
the runner then shows what the test printed. The tests run in parallel,
one process per core; the report lists them in file and source order
(`file.pat::test_name ... ok`), then the output of each failure, then
the count, and the exit status is non-zero when any test failed. A file
that does not load or check, or that defines a `test_` function the
runner cannot call bare, is reported once as `ERROR` and counts as a
failure. `--interp` runs the tests in the interpreter.

`patc file.pat [-o out] [--release] [--no-overflow-checks] [--lib] [--pymodule] [--link name]
[--target wasm]` compiles one entry (spec/ownership.md §9 for the
library and Python outputs); `patfmt` formats files (spec/style.md); `pat-lsp` is the
language server (used by the VS Code extension in `editors/vscode/`):
diagnostics on every edit (edits arrive incrementally), hover,
go-to-definition, completion (after a dot, the members of the
receiver's type; otherwise the names in scope, keywords and the
prelude) and rename: a local in its function, a program item in every
module, a field or a method by its owner's type (its definition, the
uses whose receiver has that type, the constructor's keywords; a use of
unknown receiver type makes the rename refuse when another type has a
member of the same name). The program is analyzed with the runtime
library appended (as `pat check` does), so a `from std.plot import
Figure` resolves: hover and go-to-definition reach the library's
source on disk (the runtime dir found from `$PAT_RUNTIME` or an
ancestor of the `pat-lsp` executable — a build in the repo; else the
sources are materialized under `~/.cache/pat-lsp/`), and a std file
opened in the editor resolves its own names. Rename refuses a
standard-library name.

## The notebook kernel

`pat kernel` serves a notebook (a notebook engine) over JSON lines: one
request a line on stdin, one answer a line on stdout (the first,
`{"ready": true}`, once the runtime library is compiled). A notebook is
a list of cells, each a transformation of the state: the names the
cells bind or define. The cells run on the REPL's JIT session; what a
cell prints goes to its `output`, not to the protocol.

The engine takes each cell's effects from the checker (the borrow
module's `cell_effects`): the names it **reads** (through the functions
and the methods of the types it names too), the names it **binds**
(bindings, assignments, definitions, imports) and the names it
**mutates** (in place or consumed: `x.append(...)`, `x.f = ...`,
`x[i] = ...`, a `var self` or `own self` method, a `var` or `own`
argument, `move x`, a function body assigning a global). A local named
like a global counts for the global: the analysis errs toward running
more, never less.

- Running a cell: each value it mutates is cloned first (the values kept
  for the earlier cells stay as they were), the cell runs, and the
  values it bound or mutated are kept.
- Editing cell k (or inserting, deleting): the session goes back to the
  state after cell k-1 (the session after the runtime library, then
  cells 0..k-1 checked again, their values put back), runs cell k, then
  each later cell runs when it reads or mutates a name changed so far,
  else is checked again and its values put back (its output kept). A
  cell that does not check reads every name. The state after an edit is
  the state of the edited notebook run from the start.

| request | answer |
|---|---|
| `{"op": "append", "source": s}` | `{"cell": c}` |
| `{"op": "run_all", "cells": [s, ...]}` | the notebook replaced, run: `{"cells": [c, ...]}` |
| `{"op": "edit", "index": k, "source": s}` | `{"ran": [k, ...], "cells": [...]}` |
| `{"op": "insert", "index": k, "source": s}` | a cell before k: as `edit` |
| `{"op": "delete", "index": k}` | as `edit` |
| `{"op": "save_state", "path": p}` | the state written to p: `{"saved": p}` |
| `{"op": "open_state", "path": p, "cells": [s, ...]}` | the notebook opened from a saved state: `{"ran": [...], "cells": [...]}` |
| `{"op": "cells"}` | `{"cells": [...]}` |
| `{"op": "state", "width": n}` | `{"state": [{"name", "type", "value", "bound_by", "changed_by"}, ...]}` (the value as `print` shows it, cut at n characters; null for a function or a type) |

`save_state` writes each cell's source, effects, error and output, the
values it bound or mutated (the runtime's value codec: numbers,
strings, lists, tuples, sets, dicts, class instances, enums, ndarrays),
and what the functions the cells defined read and mutate. A cell holding
a value the codec cannot write (a function, a lock, a channel, a file,
a generator) is marked. `open_state` puts back each cell whose source is
the saved one at its place and whose reads no cell run before it
changed: its values decoded, its output kept, nothing run; the other
cells run as after an edit. The 50-cell notebook opens in 0.15 s,
running none of them (a whole run: 0.7 s).

A cell `c` is `{"index", "source", "error", "output", "ms", "ran",
"reads", "binds", "mutates"}`: `error` is null, a check error, or
`"panic"` (the panic's message is in `output`); `ran` says whether the
request ran it.

SIGINT stops the cell the kernel runs: its code checks for an interrupt
at each function's entry and each loop's back edge, and the cell ends
in a panic (`output` has `panic: interrupted`); the session goes on with
its state (the earlier cells' values; what the stopped cell had already
changed in place stays changed, as after any panic). A cell stops at the
next check: compiled pat code is checked (the cells, their functions,
the standard library's pat functions); a call into the C runtime (a
long sort, a blocking read) finishes first. SIGINT between requests is ignored. The kernel exits when its parent
process ends (its client gone while a cell runs). The checks cost
about 3% in a tight loop. `tools/notebook_bench.py` times the engine on a 50-cell
notebook: after the warm-up (about 2.5 s), a cell runs in about 14 ms.

## The wasm target

`patc file.pat -o file.wasm --target wasm` builds a WebAssembly module
for WASI preview 1 (wasm32-wasip1) through the LLVM backend;
`wasmtime run --dir=. file.wasm` runs it (`--dir` grants the files the
program opens). The build needs a WASI sysroot (`brew install
wasi-libc`, or `PAT_WASI_SYSROOT`) and `wasm-ld` (`brew install lld`).

The target leaves out what WASI preview 1 cannot carry: tasks and async
(one thread, no stack switching), `std.net` (no sockets), `std.python`
and `extern` C functions. A program that uses one is refused at build
time with the feature named. Everything else — the values, ownership,
errors, files, printing — behaves as in the other modes:
`MODES=wasm tools/sweep.sh` runs the examples under wasmtime and
compares them with the interpreter.

Values keep 64 bits on the 32-bit target: an `int` is an `i64`, and
the runtime's element and argument arrays hold 64-bit slots whatever
the pointer width.

## Build flags

`patc` compiles the runtime with `-O2`, plus `-g` for a dev (Cranelift)
build. `patc --release` compiles the program's LLVM module with `-O3`
and adds `-flto` to it, to the runtime and to the link when the
toolchain supports it (clang with a linker that reads LLVM bitcode,
checked once): the runtime's small helpers then inline into the
program. A library (`--lib`, `--pymodule`) gets no `-flto`, since its
objects go to another linker. `--target wasm` tries `-flto` with wasm-ld
and builds without it when wasm-ld cannot read the compiler's bitcode.
The LLVM module states the target triple clang uses.

On Linux, a native executable (dev or release) is linked with mimalloc
(runtime/vendor/mimalloc, vendored, MIT): it replaces the C library's
`malloc`, `free`, `calloc` and `realloc` for the whole program, C code
called through `extern` included, so memory still passes freely between
the two. glibc's allocator takes locks and atomics once a program has
threads; a threaded program allocating per item gains most (an aligner: 13%
fewer cycles on 8 threads). It is compiled once into the cargo target
directory. A library (`--lib`, `--pymodule`) keeps its host's allocator,
and so does a build under a sanitizer (`PAT_CFLAGS=-fsanitize=...`),
which intercepts `malloc` itself. Other systems keep their own.

## Environment

| Variable | Effect |
|---|---|
| `PAT_THREADS` | the task pool's worker count (default: the CPU count) |
| `PAT_CFLAGS` | extra flags for the C compiler and linker when `patc` builds the runtime and links a program, added after the default flags (the last `-O` wins), e.g. `-fsanitize=address -g` |
| `PAT_MEMSTATS` | when set, a compiled program prints its live value counts per kind at exit |
| `PAT_WASI_SYSROOT` | the WASI sysroot for `--target wasm` (default: Homebrew's wasi-libc) |
| `PAT_DEBUG_PTR` | when set, every `ptr[T]` dereference in a compiled program checks for a null pointer and panics (`RuntimeError: access through a null pointer`, as the interpreter always does) instead of faulting; off by default, cost when off is one predictable branch per deref |

`tools/sweep.sh` runs every example in the four modes (interpreter,
in-process JIT, Cranelift, LLVM) and reports whether the outputs are
byte-identical against the interpreter's;
`ASAN=1 tools/sweep.sh` does it with the runtime under
AddressSanitizer (spec/ownership.md §11); `MODES=wasm tools/sweep.sh`
runs them as wasm modules (an example the target refuses reports
`wasm=unsupported`).

## Not in v1

A registry and versioned dependencies, a lock file,
`pat build --lib` / `--pymodule` passthrough (use `patc`), build scripts.
