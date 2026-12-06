# pat standard library — core API surface

## Prelude (auto-imported into every module)

`print`, `len`, `range`, `type`, `type_desc`, `list`, `dict`, `set`, `Option`, `Some`,
`None`, `Result`, `Ok`, `Err`, `Arc`, `Mutex`, and Python's `abs`, `min`,
`max`, `sum`, `round`, `sorted`, `any`, `all`, `enumerate`, `zip`
(below)

Prelude names never need to be imported: `list(range(3))`, `print(x)`,
`Some(1)` all work with no `import`. Importing a prelude name explicitly is
allowed but redundant (it aliases the prelude name).

- `type(x) -> type` — the runtime type descriptor of `x`, comparable with
  `==` against type names: `type(42) == int`, `type(v) == Vec2`,
  `type(Some(1)) == Option`
- `type_desc(x) -> str` — the static type of `x` as text, with every user
  class and enum it reaches spelled out, for frameworks that read a
  handler's or a model's type (patapi: JSON validation, OpenAPI). The
  first line is the type (`fn(int, User) -> list[User]`,
  `Option[str]`, `Pair[int, str]`); each further line defines one class
  or enum, once, in the order first reached: `class User: id: int,
  name: str` and `enum Shape: Circle(float), Empty`. A field with a
  default ends in ` = ` and the default as JSON when it is a literal
  (`tags: list[str] = []`, `name: str = "x"`, `best: Option[T] = null`, a
  unit enum variant as its name in quotes, `set()` and `list()` as `[]`,
  `dict()` as `{}`), ` = ?` otherwise; a field
  with constraints (spec/types.md, *Type aliases and constraints*) has
  them after its type as a JSON object: `age: int @{"ge":0}`.
  `type_desc(User)` of a (non-generic) class's or enum's name describes
  that type (a framework's `response_model`). Inside a
  generic function or a method with type parameters it gives the
  instance's type: each call gets an instance at its type arguments
  (`app.get("/u/{id}", get_user)` reads `get_user`'s type). `x` is not
  evaluated: the compiler writes the text in place of the call.
- `range(stop) -> range`, `range(start, stop) -> range`,
  `range(start, stop, step) -> range` — a lazy, immutable sequence of
  ints (Python semantics: `step > 0` counts up while `< stop`, `step < 0`
  counts down while `> stop`; `step == 0` panics with a `TypeError`,
  [a fault](types.md#what-try-catches)). `a..b` is
  `range(a, b)`. A range holds its three bounds, whatever its length:
  it iterates (`for`, comprehensions), has `len(r)`, `r[i]` (negative
  from the end), `x in r`, equality and hashing as the sequence it
  denotes (`range(0, 3, 2) == range(0, 4, 2)`), and prints as the call
  that builds it (`range(0, 3)`). `list(r)` materializes it. A function
  that only iterates takes `Iterable[int]` and is given the range itself;
  one taking `list[int]` is given `list(range(n))`.

- Python's builtins (std.builtins, runtime/std/builtins.pat), called by
  name; a module that defines or imports a function of one of these
  names calls its own. Each form is a call (a builtin is not a value:
  `xs.map(abs)` names a function the program defines).
  - `abs(x)` — a signed number without its sign (`abs(-0.0)` is `0.0`).
  - `min(a, b, ...)`, `max(a, b, ...)` — the smallest / largest of two or
    more values of one `Ord` type, the first on a tie;
    `min(xs)`, `max(xs)` — of an `Iterable[T]`'s elements (an empty one
    panics: Python's ValueError); `min(xs, default = d)` gives d for an
    empty xs; `min(xs, key = f)` and `min(a, b, key = f)` compare f(x).
  - `sum(xs)`, `sum(xs, start)` — start (T's zero by default) plus the
    elements, added left to right.
  - `round(x) -> int`, `round(x, n) -> float` on a `float`: to the nearest
    integer or n decimals (n < 0: tens, hundreds), a tie to the even
    digit, decided on x's exact value as Python does (`round(2.675, 2)` is
    `2.67`: 2.675 is stored a little under).
  - `sorted(xs) -> list[T]`, with `key = f` and `reverse = true`: a new
    list, stable in both directions; f is called once per element.
  - `any(xs)`, `all(xs)` on an `Iterable[bool]`, stopping at the first
    element that decides.
  - `enumerate(xs)`, `enumerate(xs, start)` (or `start = n`) — the
    `(index, element)` pairs; `for i, x in enumerate(xs)` counts beside
    the loop, without building them.
  - `zip(xs, ys)`, `zip(xs, ys, zs)` — the tuples of elements at the same
    position, as many as the shortest has: a `list` of tuples.

- Conversions — `int(x)`, `float(x)`, and one per fixed-width type:
  `int8(x)` .. `uint64(x)`, `float32(x)`, `float16(x)`, `bfloat16(x)`,
  from any number (spec/types.md, *Numeric behavior*: checked; a float
  truncates toward zero into an integer type).
- Wrapping arithmetic on `int` and the integer types — `a.wrapping_add(b)`,
  `a.wrapping_sub(b)`, `a.wrapping_mul(b)`, `a.wrapping_neg()`: the low
  bits of the exact result (the operators panic on overflow).
- Checked arithmetic on `int` and the integer types —
  `a.checked_add(b)`, `a.checked_sub(b)`, `a.checked_mul(b)`,
  `a.checked_div(b)`, `a.checked_mod(b) -> Option[T]`: `Some(a op b)`
  where the operator gives a result, `None` where it would panic
  (overflow, a zero divisor).
- `a.count_ones() -> int` on `int` and the integer types: the bits set,
  among the type's width (`int8(-1).count_ones()` is 8).
- `a.trailing_zeros() -> int`, `a.leading_zeros() -> int` on `int` and
  the integer types: the zero bits below the lowest bit set, above the
  highest, among the type's width (`uint8(1).leading_zeros()` is 7; for
  zero, the width).

## Conventions across the library

Read these first; every module follows them.

- **Errors.** A function declared `throws E` raises `E` itself: call it
  plainly (`var df = read_df(path)`) and declare `throws E` in the
  caller, or catch it with `try` / `except`. `?` applies to a `Result`
  (what `open`, `read_csv` and `regex` return): it unwraps `Ok` and
  raises `Err`.
- **Lookups that can miss return an `Option`**: `list.get`, `dict.get`,
  `str.parse_int`, `Regex.find`, `DataFrame.column`, a channel's `recv`.
  Take the value with `.unwrap()` or `.expect("...")` (a fault on
  `None`), `.unwrap_or(default)`, or `match`. `?` is for Results only, so
  `df.column("a")?` is a compile error: write `df.column("a").unwrap()`.
- **Ownership.** A parameter typed `own T` moves its argument in; the
  caller's variable ends there. A builder that hands out a fresh value to
  fill gives it to the caller, and a second call moves it in:
  `fig.add_axes()` / `fig.subplots(r, c)` create axes, you draw on them,
  then `fig.attach(ax)` puts each in the figure. Matplotlib's
  `add_axes` attaches at once; pat's does not, and `savefig` raises
  `ValueError` on a figure with no axes attached.
- **Where the full signatures are.** Each module's source,
  `runtime/std/<module>.pat`, has a docstring on every public function
  and class: parameters, result, errors. Names starting with `__` belong
  to the compiler and the backends.

## std.args

- `argv() -> list[str]` — the process arguments (excluding the program name)
- `getopt(args: list[str], valued: str) -> (set[str], dict[str, str], list[str]) throws ValueError`
  — split a command line as glibc's getopt does: options anywhere, short
  letters grouped (`-2s13`), a valued option's argument joined (`-s13`)
  or the next argument, `--` ends the options, `-` alone is a file,
  `--name` a long flag, `--name=v` its value when `name` is in `valued`.
  Returns the flags met (by name), the valued options' arguments (by
  name) and the other arguments, in order. A valued option left without
  an argument, or `--name=v` on a flag, raises `ValueError`.

## std.math

Functions of `float` (an integer argument is converted explicitly:
`sqrt(2.0)`, `sqrt(float(n))`), computed by the system's math library:

- `sqrt`, `cbrt`, `exp`, `log` (natural), `log2`, `log10`
- `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `atan2(y, x)`, `sinh`,
  `cosh`, `tanh`, `hypot(x, y)`
- `floor`, `ceil`, `trunc` — a `float`, like C's and Rust's (`int(x)`
  converts; a float may be beyond `int`)
- `fabs` — the absolute value of a float (Python's `math.fabs`)
- `log1p(x)` (log(1 + x)) and `expm1(x)` (exp(x) - 1), exact near 0
- `fma(a, b, c)` — a * b + c rounded once (Python's `math.fma`)
- `isnan`, `isinf`, `isfinite` — `bool`
- the constants `pi`, `e`, `tau`, `inf`, `nan`

Like every stdlib name they are prelude names (`from std.math import
sqrt` is allowed and redundant); a program's own definition of the name
(a function, a variable, an `extern`) takes precedence.

## std.time

- `perf_counter() -> float` — seconds of a monotonic clock (Python's
  `time.perf_counter`): the start is unspecified, only differences mean
  something; for timing (`start = perf_counter()` ... `perf_counter() -
  start`). Not affected by changes of the system clock.
- `time_ns() -> int` — nanoseconds since 1970-01-01T00:00 UTC, the
  wall clock (Python's `time.time_ns`).
- `local_utc_offset(t: int) -> int` — the local time zone's UTC offset
  in seconds east at the POSIX time `t` (the C library's `localtime_r`;
  0 on the wasm target). std.datetime's local times use it.

## std.io

- `print(args...)` — each argument must implement `Display`; space-separated,
  newline-terminated. Python's `end=` and `sep=` are compile errors: a
  print writes one whole line (build the text first, or write it through
  a `File`)
- `eprint(args...)` — like `print`, to stderr (stdout is flushed first,
  so the two streams interleave in program order)
- `read_line() -> Result[str, IoError]` — read one line from stdin
  (without the newline; the empty string at end of input)
- `exit(code: int)` — end the program at once with that exit status,
  from any function: stdout, stderr and open files are flushed first; no
  `finally` block and no drop runs (C's `exit`, Python's `os._exit`
  after a flush). Ending normally, a program's status is `main`'s `int`
  result (0 for a `main` without one, 1 for an uncaught error or a
  panic), and its output is flushed as well

## std.collections

### `list[T]`

- `list(it)` — a list of the elements of one iterable (a list, set,
  dict's keys, string's chars, tuple, range, file's lines): `list(range(3))`
  is `[0, 1, 2]`, `list("ab")` is `['a', 'b']`, `list(xs)` a copy of
  `xs` (its elements are copied too: nothing is shared with `xs`); `list()` is empty (`var xs: list[int] = []` pins the element
  type). Several arguments are an error: a list of given values is the
  literal `[a, b, c]`.
- `append(var self, v: T)`
- `extend(var self, other: list[T])` — appends `other`'s elements in
  order; it stores them as `append` does, so `other` is owned: `move
  ys` (or a fresh list, or `ys.clone()` for copies)
- `len(self) -> int` (also the free function `len(x)` via the `Len` trait)
- `get(self, i: int) -> Option[T]` — a copy of the element
- `pop(var self) -> Option[T]` — removes the last element and returns it
- `reserve(var self, n: int)` — room for `n` more elements: appending
  them reallocates nothing (a capacity, not a length; `n <= 0` does
  nothing)
- `clear(var self)` — removes every element; the capacity stays
- `swap(var self, i: int, j: int)` — exchanges two elements in place
  (negative indices count from the end)
- `sort(var self)` — in place, ascending by `<`, stable (requires
  `T: Ord`: the numbers, `str`, `char`, a type implementing `Ord`). A
  list of floats sorts in a total order: the numbers ascending, `-inf`
  first and `inf` last, then every NaN; elements that compare equal
  (`0.0` and `-0.0`, two NaNs) keep their order.
- `contains(self, v: T) -> bool` (requires `T: Eq`)
- `iter(self) -> Iterator[T]`
- `map[U](self, f) -> list[U]`
- `filter(self, f) -> list[T]`
- `fold[U](self, init: U, f) -> U`
- `a[i]` read (panics with `IndexError` if out of bounds,
  [a fault](types.md#what-try-catches): `get` is the value channel); `a[i] = v` write
- `a[i:j]` slice → `list[T]` (copies of the elements)
- `a + b` on two lists is a compile error, where Python concatenates:
  `a.extend(move b)` moves b's elements onto `a`, and `a.extend(b.clone())`
  appends copies (a `+` would copy every element of both, unseen)

### `dict[K, V]`

- `dict()` constructor (`var d: dict[str, int] = {}` when empty); `{"k": v}` literal
- `K` must be `Hash + Eq` (the checker rejects unhashable key types)
- `set(var self, k: K, v: V)`
- `get(self, k: K) -> Option[V]` — a copy of the value
- `contains(self, k: K) -> bool`
- `keys(self) -> list[K]`, `values(self) -> list[V]` (copies of the values)
- `items(self) -> list[tuple[K, V]]` (copies of the values)
- `len(self) -> int`
- `remove(var self, k: K) -> Option[V]` — takes the pair of key `k` out
  and returns its value (`None` when `k` is absent); the stored key is
  dropped, and the other pairs keep their order (a key set again goes
  last). Linear in the pairs after the removed one.
- `clear(var self)` — removes every pair, dropping them in insertion
  order (each key, then its value)
- Iteration, `keys`, `values` and `items` follow the insertion order.
- `d[k]` read (panics with `KeyError` if missing,
  [a fault](types.md#what-try-catches): `get` is the value channel); `d[k] = v` write

### `set[T]`

- `{1, 2}` literal; `set(it)` — a set of the elements of one iterable;
  `set()` is empty (`var s: set[int] = set()`). A literal and `set(it)`
  keep the first of equal elements and drop the others: `{7, 8, 7}` and
  `set([7, 8, 7])` are `{7, 8}`.
- `add(var self, v: T)`
- `contains(self, v: T) -> bool`
- `len(self) -> int`
- `remove(var self, v: T) -> bool` — takes `v` out, true when it was
  there; the other elements keep their order. Linear in the elements
  after the removed one.
- `clear(var self)` — removes every element, dropping them in order

## std.str (type `str`)

- `len(s) -> int`
- `s + t -> str`; `s == t -> bool`
- `slice(self, i: int, j: int) -> str`; `s[i:j]`
- `split(self, sep: str) -> list[str]`
- `join(self, parts: list[str]) -> str` — the parts in order, `self`
  between two (`", ".join(["a", "b"])` is `"a, b"`)
- `contains(self, sub: str) -> bool`, `starts_with`, `ends_with`
- `trim(self) -> str`
- `lower(self) -> str`, `upper(self) -> str` — the ASCII letters in the
  other case, every other character as it is. Python's `lower()` also
  maps letters beyond ASCII (`"É".lower()` is `"é"`); here `"É"` stays
  `"É"`, the same in every mode
- `replace(self, old: str, new: str) -> str` — every occurrence of
  `old`, leftmost first and not overlapping, as `new` (Python's: an
  empty `old` puts `new` before each character and at the end,
  `"ab".replace("", "-")` is `"-a-b-"`)
- `parse_float(self) -> Option[float]` — the float the text spells, as
  Python's `float(s)` reads it (blanks around; `inf`, `infinity`, `nan`
  in any case), `None` where Python raises `ValueError`;
  `parse_int(self) -> Option[int]` — `[+-]digits` (blanks around),
  `None` otherwise or beyond the 64-bit range. `float(s)` and `int(s)`
  on a valid text give the same numbers and panic on any other
- `reversed(self) -> str` — the code points in reverse order
  (`"héllo".reversed()` is `"olléh"`)
- Bytes: a string is UTF-8, and these operations count its bytes
  without decoding characters (a scan of ASCII text such as FASTA or
  FASTQ, where a byte offset is also a code-point index):
  - `byte_len(self) -> int` — the length in bytes
  - `byte(self, i: int) -> uint8` — the byte at offset `i` (from the end
    when negative; out of bounds panics with `IndexError`, [a
    fault](types.md#what-try-catches))
  - `find(self, sub: str) -> int` — the byte offset of the first
    occurrence of `sub`, `-1` when there is none; `find("")` is 0
  - `find_from(self, sub: str, start: int) -> int` — the same, at or
    after byte offset `start` (a negative one is 0)
  - `byte_slice(self, i: int, j: int) -> str` — the bytes between two
    offsets, clamped and ordered as `slice` does; an offset inside a
    character's sequence panics with `IndexError`

  - `text_ptr(self) -> ptr[uint8]` — the string's bytes in place
    (`byte_len()` of them), for a loop over them at memory speed inside
    `unsafe`: read-only (a string is immutable), valid while the string
    lives

  `find` returns a byte offset, where `s[i]`, `len` and `slice` count
  code points: on text beyond ASCII, give its result to `byte_slice`
  and `byte`, not to `slice`.
- f-strings: `f"{x}"` requires `x: Display`; `f"{x:spec}"` formats by a
  spec of Python's mini-language,
  `[[fill]align][sign][#][0][width][,|_][.precision][type]`:
  `{x:.2f}`, `{n:>8,}`, `{n:#x}`, `{s:^10}`, `{r:.1%}`, `{x:.3e}`,
  `{x:g}`. Types: `s` (a string), `d b o x X c` (an int), `e E f F g G %`
  (a float, or an int converted); none: the value's own (a float with a
  precision and no type is Python's `g` keeping a `.0`). Numbers align
  right, the rest left; `0` pads after the sign, with the grouping when
  there is one (`{1234:09,}` is `0,001,234`). The digits are the exact
  value's, correctly rounded (`{0.125:.2f}` is `0.12`, as Python). The
  spec is checked at compile time; nested specs (`{x:{w}}`) are not
  supported.
- `format(x, spec: str) -> str` — the same at run time (a spec that does
  not apply to the value panics, `ValueError: Unknown format code 'd'
  for a float`); any value formats with `s` or no type, by its display

## std.char (type `char`)

- Literal: `'a'` (single-quoted, exactly one character)
- `c + d -> str` (concatenation); `c == d -> bool`, `c < d -> bool`
- `char(x)` constructor: `char` → `char`, `str` of length 1 → `char`,
  `int` → `char` (code point)
- `str(c)` converts a `char` to a 1-char `str`
- `s[i]` on a `str` yields a `char`

## std.option — `Option[T] = Some(T) | None`

- `is_some(self) -> bool`, `is_none(self) -> bool`
- `unwrap(self) -> T` (panics on `None` with `RuntimeError: called
  unwrap() on None`, [a fault](types.md#what-try-catches)), `expect(self, msg: str)
  -> T` (panics with `RuntimeError: <msg>`)
- `unwrap_or(self, default: T) -> T`
- `take(var self) -> Option[T]` — the value moved out, `None` left in
  its place (a local, a field, a list element: `ring[i].take()`); it is
  a statement's own evaluation: in a branch of a conditional
  expression or an `and`/`or` operand it is a compile error
- `map[U](self, f) -> Option[U]`
- `and_then[U](self, f) -> Option[U]`
- `or_else(self, f) -> Option[T]`

## std.result — `Result[T, E] = Ok(T) | Err(E)`

- `is_ok(self) -> bool`, `is_err(self) -> bool`
- `unwrap(self) -> T` — on `Err(e)`, panics with `RuntimeError: called
  unwrap() on Err: <e's report>` ([a fault](types.md#what-try-catches): the error leaves the declared
  channel, no `try` catches it; `?` keeps it declared); `expect(self,
  msg) -> T` — on `Err(e)`, panics with `RuntimeError: <msg>: <e's
  report>` (the report is what an uncaught error prints, `E: message`)
- `unwrap_or(self, default: T) -> T` — the `Ok` value, else `default`
  (`read_line().unwrap_or("")`)
- `map[U](self, f) -> Result[U, E]`
- `map_err[F](self, f) -> Result[T, F]`
- `and_then[U](self, f) -> Result[U, E]`
- `?` — early-return on `Err`, converting via `From`

## Generators — `Iterator[T]`

A generator is what a call of a function declared `-> Iterator[T]` that
yields returns ([types.md, Generators](types.md#generators)). Its
methods take a `var` receiver:

- `next(var self) -> Option[T]` — run the body to its next `yield v`:
  `Some(v)`; `None` once it has ended
- `throw(var self, e) -> Option[T]` — raise the error `e` at the `yield`
  the generator waits at; the next item, `None` if the body ends there,
  or the error that leaves it (raised by `throw`). On a generator not
  started, or ended, `e` is raised at once.
- `close(var self)` — raise `GeneratorExit` at the `yield` it waits at
  (its `finally` blocks run); the other error that leaves the body is
  raised by `close`, a `yield` instead is a fault (`RuntimeError:
  generator ignored GeneratorExit`); nothing on a generator not started
  or ended
- A generator prints as `<generator>`.

## std.sync

- `Arc[T]`: `Arc(x)` constructor; `.clone()` bumps the refcount; derefs to `T`
- `Rc[T]`: same, single-threaded
- `Mutex[T]`: `Mutex(x)`; `lock(self) -> MutexGuard[T]` (blocks until
  acquired); the guard derefs to `T`, mutably
- `RwLock[T]`: `read(self) -> RwLockReadGuard[T]`,
  `write(self) -> RwLockWriteGuard[T]`
- `lock`/`read`/`write` take a shared receiver: interior mutability is the
  lock's job, so a `Mutex` shared through an `Arc` can be locked.
- Deref: an `Arc`/`Rc` or a guard sees the inner value's methods, fields,
  indexing, `len`, iteration, equality and display. A mutating method or
  assignment through a guard needs a `MutexGuard` or an
  `RwLockWriteGuard` (the guard binding must be `var`); through an
  `Arc`/`Rc` or a read guard it is a compile error (`cannot call mutating
  method ... through Arc[...]`).
- Guards of plain values: `get(self) -> T` reads a copy, `set(var self,
  v: T)` replaces the value (not on a read guard).
- A guard unlocks when dropped (scope end, `del`, the end of a `with`
  block). Display: an `Arc`/guard shows the inner value; a lock shows
  `Mutex(<value>)` / `RwLock(<value>)`.
- Poisoning: spec/ownership.md §8.
- `Channel[T]`: `Channel(capacity)` — a queue between tasks, `T: Send`
  (checked where an item is sent or received). A channel is shared by
  its handles: `.clone()` gives another handle to the same queue, and a
  task spawned on a handle shares it (the usual task borrow,
  spec/ownership.md §10). The capacity bounds the items queued;
  `Channel(0)` has no bound; a negative capacity panics (`RuntimeError:
  Channel: the capacity must be at least 0`). Every method takes a
  shared receiver.
  - `send(self, x: own T)` — queues `x`, blocking while the channel is
    full; `x` is stored, as by `append` (an owned value moves in).
    Sending on a closed channel panics (`RuntimeError: send on a closed
    channel`).
  - `recv(self) -> Option[T]` — the oldest item, blocking while the
    channel is empty and open; `None` once it is closed and drained.
  - `try_recv(self) -> Option[T]` — the oldest item, `None` when none
    is queued.
  - `close(self)` — no more sends; the receivers drain what is queued,
    then get `None`. Closing twice changes nothing.
  - `len(self) -> int` — the items queued.
  - Items leave in the order they were queued. The items still queued
    when the last handle goes are dropped with the channel.
  - A thread blocked in `send` or `recv` waits as a joining thread
    does (std.task): the queued tasks run on other threads meanwhile,
    so workers blocked on an empty channel never starve the task that
    fills it.
  - The use: workers that keep their state across the batches they
    pull, and a collector that puts the results back in order —

    ```pat
    def worker(jobs: Channel[GpuBatch], done: Channel[Hits]):
        """Align every batch pulled from `jobs`, one `Work` for all of them.

        jobs: the batches.
        done: their hits, each sent as it is done.
        """
        var w = Work()
        while true:
            match jobs.recv():
                case Some(b):
                    done.send(align(w, b))
                case None:
                    return

    def main():
        """Feed the workers, then collect."""
        var jobs: Channel[GpuBatch] = Channel(2 * N)
        var done: Channel[Hits] = Channel(0)
        var ts: list[Task[none]] = []
        for i in range(N):
            ts.append(spawn worker(jobs, done))
        for b in batches():
            jobs.send(b)
        jobs.close()
        for t in move ts:
            t.join()
        done.close()
        emit_in_order(done)
    ```
- `Atomic`: `Atomic(x)` — an `int` shared between tasks, every
  operation sequentially consistent; `.clone()` shares it. `load(self)
  -> int`; `store(self, v: int)`; `add(self, d: int) -> int`, the value
  before the addition (an addition that overflows panics as `+` does,
  the value unchanged); `compare_exchange(self, expected: int, new:
  int) -> bool`, which stores `new` and gives true when the value was
  `expected`.
- Display: `Channel(n)` with `n` the items queued; `Atomic(v)`.

## std.fs

- `File`: `open(path: str, mode: str) -> Result[File, IoError]`
  - `read_line(var self) -> Result[str, IoError]`
  - `write(var self, s: str) -> Result[none, IoError]` — buffered: the
    text reaches the file when it is closed (or dropped, or the program
    ends), or when the program next opens, reads, tests or removes a
    file — so the program always sees its own writes
  - closed on drop (RAII)
  - `read(var self) -> Result[str, IoError]` — the rest of the file
  - `lines(var self) -> Result[list[str], IoError]` — the remaining lines
    (without trailing newlines)
  - `next(var self) -> Option[str]` — the next line without its
    newline, `None` at the end: a `File` is an iterator, and `for line
    in f` reads one line a pass (a file of any size in constant memory)
  - reading or writing a closed file panics with `RuntimeError: file is
    closed` ([a fault](types.md#what-try-catches): a correct program does not use a file it closed)
- `read_file(path: str) -> Result[str, IoError]` — a file's text: bytes
  that are not well-formed UTF-8 are an `IoError` (read them with
  `read_bytes`)
- `read_bytes(path: str) -> Result[list[uint8], IoError]` — a file's bytes
- `write_file(path: str, contents: str) -> Result[none, IoError]`
- `exists(path: str) -> bool`
- `remove(path: str) -> Result[none, IoError]`

## std.csv

Delimited text (RFC 4180): the separator is one ASCII character (`','`,
`'\t'`; a quote or a line break panics with a `RuntimeError`,
[a fault](types.md#what-try-catches)). A field that
starts with `"` runs to the closing quote, `""` inside it is a quote, and
the separator and line breaks inside it are text. Every text parses: a
quote left open runs to the end of the text, and what follows a closing
quote up to the separator is kept, so bad input yields fields, never an
error.

- `csv_split(line: str, sep: char) -> list[str]` — one record (a final
  `\n` or `\r\n` is dropped); `csv_split("", ',')` is `[""]`
- `csv_join(fields: list[str], sep: char) -> str` — quotes a field that
  holds the separator, a quote or a line break
- `read_csv(path: str, sep: char) -> Result[list[list[str]], IoError]` —
  every record of the file (a quoted field may span lines; blank lines
  are skipped; `\r\n` line ends are accepted)
- `write_csv(path: str, rows: list[list[str]], sep: char) -> Result[none,
  IoError]` — one `csv_join` line per row

## std.re

POSIX extended regular expressions, compiled by the C library's
`regcomp` (`[0-9]+`, `(a|b)`, `{2,3}`, `^`, `$`, bracket classes such as
`[[:digit:]]`). The unit is a UTF-8 character (`é+` matches `éé`, `.`
matches `é`: the compile sets a UTF-8 `LC_CTYPE`); after an empty match
the search resumes one character further, so the methods never loop.

- `regex(pattern: str) -> Result[Regex, ValueError]` — the error message
  comes from the C library and differs between systems
- `Regex`:
  - `matches(self, s: str) -> bool` — the pattern occurs in `s`
  - `find(self, s: str) -> Option[str]` — the first match
  - `groups(self, s: str) -> Option[list[str]]` — the first match, then
    each parenthesized group (`""` for a group outside the match)
  - `find_all(self, s: str) -> list[str]` — every match, left to right,
    none overlapping (empty matches included: `x*` on `"xa"` is `["x",
    "", ""]`)
  - `replace(self, s: str, repl: str) -> str` — every match replaced;
    in `repl`, `\0` to `\9` are the match and its groups, `\\` a
    backslash
  - `split(self, s: str) -> list[str]` — the text between the matches

## std.gzip

Compressed files through zlib (the target's `-lz`; not on the wasm
target).

- `gz_open(path: str, mode: str) -> Result[GzFile, IoError]` — `"r"`
  reads gzip, BGZF (the concatenated gzip blocks of htslib: `.vcf.gz`,
  `.bam`'s container) or uncompressed text, from a file or a pipe
  (`"/dev/stdin"`); `"w"` writes gzip; `"bgzf"`
  writes BGZF: 65,280-byte blocks, each a gzip member with the `BC` extra
  field, then the standard end-of-file block (the BGZF layout of the
  SAM/BAM specification, §4.1)
- `GzFile` (closed on drop; the BGZF end marker is written then too):
  - `read_line(self) -> Result[str, IoError]` — without the newline; `""`
    at the end
  - `lines(self) -> Result[list[str], IoError]` — the remaining lines
  - `next(var self) -> Option[str]` — the next line, `None` at the end:
    `for line in g` streams the file one line a pass
  - Reading in place, for a parser that keeps a few lines of many (a
    FASTQ sampler): the line last read by `next`, `read_line` or
    `skip_line` stays in the read buffer until the next read.
    - `skip_line(var self) -> int` — the next line passed over without
      making a string: its length in bytes without the newline, -1 at
      the end
    - `line_byte(self, i: int) -> uint8` — a byte of it (from the end
      when negative; out of the line, an `IndexError` panic)
    - `line_slice(self, i: int, j: int) -> str` — its bytes `i` to `j`
      as a new string (`0 <= i <= j <=` its length, else an
      `IndexError` panic)
    - `line_text(self) -> str` — all of it as a new string (`""` when
      there is none)
  - `read(self) -> Result[str, IoError]` — the rest
  - `write(self, s: str) -> Result[none, IoError]`
  - `close(self)`
  - reading a file opened for writing (or the reverse), or a closed one,
    panics with a `RuntimeError` ([a fault](types.md#what-try-catches))

## std.array

The functions over native arrays (spec/types.md, *Native arrays*):

- `matmul(a: ndarray[T, 2], b: ndarray[T, 2]) -> ndarray[T, 2]` — the
  matrix product (the inner extents must agree, else a panic)
- `inv(a: ndarray[T, 2]) -> ndarray[T, 2]` — the inverse of a square
  matrix (Gauss-Jordan with partial pivoting; a singular matrix panics
  `RuntimeError`)
- `eigh(a: ndarray[T, 2]) -> (ndarray[T, 1], ndarray[T, 2])` — the
  eigendecomposition of a symmetric `float` or `float32` matrix
  (NumPy's `eigh`): the eigenvalues ascending, and the eigenvectors as
  the columns of the second array (`r[1][:, k]` goes with `r[0][k]`).
  The lower triangle is read. Computed in double precision by the
  system's LAPACK (`dsyevd`: Accelerate on macOS, OpenBLAS on Linux)
  where the process has one, else by Householder tridiagonalization
  and implicit QL — the same steps in every mode. A non-square or
  non-float matrix panics `RuntimeError`
- `a ** n` on a rank-2 array with an int exponent — the matrix power by
  repeated squaring; a negative exponent inverts first, so `a ** -1` is
  `inv(a)` (a non-square array panics `RuntimeError`). Other element-wise
  operators on two arrays stay element by element (`a * b` is the
  Hadamard product, as in NumPy — use `matmul(a, b)` for the product)
- a shape mismatch, an empty reduction, a write to a read-only array or
  a reshape that does not fit panics with a `RuntimeError`
  ([a fault](types.md#what-try-catches): the shapes are the program's own)
- `save_npy(path: str, a: ndarray[T, N]) -> Result[none, IoError]` —
  NumPy's `.npy` format (version 1.0, little-endian, C order; NumPy
  writes the same bytes); a `bfloat16` array has no `.npy` dtype (an
  `IoError`)
- `load_npy(path: str) -> Result[ndarray[T, N], IoError]` — T and N
  from the expected type (`var a: ndarray[float32, 2] =
  load_npy(p)?`); a file of another dtype or rank, or in Fortran order,
  is an `IoError` naming what it holds
- `map_npy(path: str) -> Result[ndarray[T, N], IoError]` — like
  `load_npy`, but the file is mapped read-only (`mmap`) rather than read:
  a large file costs no copy, and writing an element panics. (The
  interpreter and the wasm target read the file; the array is read-only
  all the same.)

## std.task — the thread pool (goroutine-like tasks)

- `spawn(f) -> Task[T]` — `f` must be `Send`; runs on the thread pool, in
  parallel with other tasks (no GIL). Pool size defaults to the CPU count.
- `Task[T].join() -> T` — block the current task until the result is ready;
  **re-raises the task's exception if it failed** (catch with `try/except`)
- `Task[T]` implements `Future[T]` — `await task` waits for the result
  without blocking a thread; raises if the task failed
- Dropping a `Task` without joining detaches it; a detached task that
  fails is reported through a hook (default: printed to stderr)
- `par_map[T, U](xs: list[T], f) -> list[U]` — parallel map across the
  pool; requires `T: Send`, `U: Send`; re-raises the first worker error
- `set_threads(n)` — the pool's size: the threads that run queued
  tasks, set before its first task (`n` at least 1; a call once the
  pool has started panics). The interpreter checks `n` and schedules
  as below, one task running at a time.
- Runtime (compiled programs): the pool is started on the first `spawn`
  with `set_threads`'s count, else `PAT_THREADS` workers, else the CPU
  count. A thread waiting in `join`/`await`/`block_on` for a task
  runs that task when it is still queued (join-first). Otherwise, and
  in a channel's `send` or `recv`, the waiting thread gives its place
  in the pool up while it waits: when tasks are queued and no
  thread of the pool is idle, a temporary worker stands in for it and
  runs queued tasks. There are never more stand-ins than waiting
  threads: once its waiter resumes, a stand-in finishes the task it
  runs and ends. So tasks that join other tasks never deadlock the
  pool, a waiting thread never carries on its stack a task that could
  wait for the waiter's next step, and the threads running tasks stay
  at the pool's size plus the threads outside it (main): a program
  that keeps a window of tasks queued and joins the oldest runs on
  `set_threads(n)` workers and its main thread, never more.
- The interpreter (the reference semantics) runs one task at a time
  and switches only where a task waits: `spawn` evaluates the call's
  arguments, queues the task and the spawner goes on; a `join`/`await`
  of an unfinished task runs that task first (join-first, as the pool)
  if it can run, a `recv` on an empty open channel, a `send` on a full
  one or a `lock`/`read`/`write` of a lock another task holds runs the
  oldest runnable task, and a task that finishes hands over to its
  joiner if it waits, else to the oldest runnable one. The oldest is
  the first spawned, `main` before every task; a task is runnable when
  it is queued, or when what it waited for happened (an item queued, a
  channel closed, room made, a lock released), and it runs once the
  current one waits or ends. A task runs until it waits: a loop that
  polls a lock or an `Atomic` without waiting keeps running, and the
  tasks it polls for never run. Each task runs on its own stack within
  the interpreter's thread: a task that waits is suspended, and it
  resumes where it waited. At `main`'s end (and at the end of each
  REPL entry) the remaining tasks run to completion in spawn order.
  The schedule depends on the program alone: a run prints the same
  bytes every time, and that order is one of those the parallel
  program may take. Every task blocked with none runnable is a
  deadlock: `main` panics, naming each wait — `RuntimeError: deadlock:
  main joins task 1 (worker); task 1 (worker) receives from an empty
  channel` (a task is named by its spawn number and its function; the
  waits are `joins`, `waits at its end for`, `receives from an empty
  channel`, `sends to a full channel`, `locks a lock a blocked task
  holds`). The compiled programs have no deadlock detection: a
  deadlocked program waits forever.
- Detached failures: at program end (after `main` completes normally)
  every task is drained and each failed task that was never joined or
  awaited is reported on stderr, in spawn order: `detached task failed:
  <TypeName>: <message>` (declared error) or `detached task failed:
  panic: <message>` (panic). The exit code is `main`'s.
- Print statements from parallel tasks never interleave: a print
  statement holds stdout from its first value to its newline.

## std.future — cooperative futures (coroutine-like)

- `async def f(...) -> T` — returns `Future[T]` (the call runs nothing)
- `await fut` — the future's value; its declared error is raised here
- `block_on(fut) -> T` — run a future on an event loop until done (from
  synchronous code); **re-raises the future's exception if it failed**
- `gather(futures: list[Future[T]]) -> Future[list[T]]` — run the
  futures concurrently; the results in the futures' order, or the first
  error (in that order) once all are done
- `sleep(seconds: float) -> Future[none]` — suspend without blocking the
  thread
- `yield_now()` — give the event loop's other ready futures a turn: the
  calling one goes to the back of the ready queue, and the next ready one
  runs at once (a direct switch, some 15 ns). A plain function may call
  it, not only an `async` one: futures are stackful, so a future driven
  by `gather` yields from any depth of its calls. With no other future
  ready, or outside an event loop (the interpreter drives each future to
  its end), it does nothing. The use: interleaving work that waits on
  memory — `p.prefetch(i)`, then `yield_now()`, then read `p[i]`, while
  the other futures compute.
- `spawn_blocking(<expr>)` — run blocking work on the thread pool from
  inside a future (the bridge between the two models): the expression
  is the work, like `spawn` (its errors are captured in the returned
  `Task`, re-raised at `await`/`join`)
- Scheduling is deterministic: the ready futures run in FIFO order,
  `gather` queues its futures in order, timers fire by deadline (then
  registration order). `await task` waits for a pool task without
  blocking the event loop. A panic in a future ends the program (or the
  task running the event loop) at once.

## std.net — TCP over the event loop

- `listen(host: str, port: int) -> Result[Listener, IoError]` — bound and
  listening; port 0 picks a free port
- `Listener.accept() -> Future[Conn]`, `Listener.port() -> int`,
  `Listener.close()`
- `connect(host: str, port: int) -> Future[Conn]`
- `Conn.read(n: int) -> Future[str]` — up to `n` bytes (`""` at end of
  stream); `Conn.write(s: str) -> Future[none]` — all of `s`;
  `Conn.close()`
- The futures raise `IoError` when awaited (messages: `connect
  host:port: Connection refused (os error 61)`); a socket is closed when
  its last holder drops it.
- Awaiting a read, a write or an accept on a socket the program closed
  panics with `RuntimeError: read: the connection is closed` (`write:`,
  `accept: the listener is closed`), [a fault](types.md#what-try-catches),
  as a closed file's read does.

## std.http — HTTP client

- `http_get(url: str) -> Future[str]` — an HTTP/1.0 GET of an `http://`
  URL: the body of a 2xx response; otherwise an `IoError` (`HTTP 404`).
  `https://` is an `IoError` (no TLS).

## std.process — child processes and the environment

Compiled modes (`pat run`, `patc`); the interpreter reports the names
as unknown.

- `start_process(argv: list[str], cwd: str = "") -> Result[Process,
  IoError]` — start a program (found on PATH when its name has no slash)
  with its stdin, stdout and stderr on pipes; a program that does not
  start is `IoError("start x: No such file or directory (os error 2)")`
- `Process`: `stdin`, `stdout`, `stderr` (`File`s), `pid`
  - `send(self, text: str) -> Result[none, IoError]` — write to its stdin
    and flush (a plain `stdin.write` stays in the buffer): a line sent,
    then `stdout.read_line()`, is one exchange
  - `kill(self)` — SIGKILL
  - `interrupt(self)` — SIGINT (`pat kernel` stops the cell it runs)
  - `wait(self) -> int` — its stdin closed, then its exit status (128 +
    the signal that ended it)
- `run_process(argv: list[str], input: str = "", cwd: str = "") ->
  Result[ProcessOutput, IoError]` — run to the end: `input` on its stdin,
  then its stdout and stderr read (`status`, `out`, `err`)
- `interrupt_process(pid: int)` — SIGINT to a process by its id (a
  thread that does not own the `Process` interrupts it)
- `env_var(name: str) -> Option[str]` — an environment variable
- A program that starts a process ignores SIGPIPE: a write to a child
  that ended is an `IoError`.

## std.python — embedding Python

- `py_run(code: str) -> Result[none, ValueError]` — run statements
  in Python's `__main__`; state persists across calls.
- `py_eval(expr: str) -> Result[str, ValueError]` — evaluate an
  expression in `__main__` and return `str()` of its value.
- A Python exception comes back as the `Err`: a `ValueError` whose
  message is the exception's text (`division by zero`); nothing is
  printed by Python.
- libpython is loaded at run time, on the first call: from
  `PAT_LIBPYTHON` if set, else from the locations the `python3` on the
  PATH reports (`sysconfig`). No build-time dependency on Python. Python
  3.12 or later. The same in the interpreter and in compiled programs.

## std.ptr

- `ptr[T]` — raw, non-owning; `null() -> ptr[T]`; `is_null(self) -> bool`;
  `==` compares addresses; displays as `<ptr>` / `<null>`; `Copy`
- `own ptr[T]` — owning; freed on drop (the C allocator); passing it to
  an `own ptr` parameter of a C function hands it over (no double free)
- With `PAT_DEBUG_PTR=1` in the environment, every `p[i]` / `p[i] = v`
  in a compiled program first checks for a null pointer and panics
  (`RuntimeError: access through a null pointer`, as the interpreter
  always does) instead of faulting; the check is off by default.
- `ptr[T]` is a sequence of `T` values in memory, each at `T`'s width:
  1, 2 or 4 bytes for the fixed-width types of that size, N lanes packed
  for a `simd[T, N]` (N times T's width), 8 for every other type (a box
  type's element is its reference). Inside `unsafe`:
  - `alloc(n: int) -> ptr[T]` — room for `n` values, zeroed, from the C
    allocator (`T` is the expected type's: `var p: ptr[int] = alloc(8)`)
  - `p[i]` — the value at index `i`; for a box type, a new reference to
    it. `p[i] = v` stores `v` (a box type's reference moves in; the value
    the slot held is not released: the program manages what it stores);
    `p.take(i) -> T` moves the value out (a box type's reference is the
    caller's: the slot no longer counts as holding it)
  - `p.resize(n: int) -> ptr[T]` — the values moved to room for `n` (C
    `realloc`; the room past the old values is not zeroed); `p` is no
    longer valid
  - `p.free()` — gives the memory back (the values in it are not released)
  - `p.offset(n: int) -> ptr[T]` — the address of the value at index `n`
  - `p.prefetch(i: int)` — a hint that the value at index `i` will be
    read soon: compiled programs ask the processor to load its cache line
    (release builds; the interpreter and development builds do nothing).
    It reads nothing itself, so any index is allowed
  - `p.to_str(n: int) -> str` on a `ptr[uint8]` — a new string of the
    first `n` bytes, copied; they are UTF-8 (the interpreter checks;
    otherwise undefined behaviour)
  - `p.addr() -> int` — the address; `ptr_at(a: int) -> ptr[T]` — the
    pointer at an address (`T` the expected type's)
  - `p.meta(i) -> T`, `p.data(i) -> T`, `p.set_data(i, x)` — `p[i]` and
    `p[i] = x` with a memory class, a promise the compilers act on: a
    `meta` read (a word of a runtime structure, such as an array's
    header) never reads memory a `data` access (an array's element)
    touches. LLVM then keeps such words in registers across element
    writes (runtime/std/array.pat's indexing). Breaking the promise is
    undefined behaviour
- no bounds are checked: an index outside what was allocated, a freed
  pointer, or a box element read before it is stored is undefined
  behaviour, as in C

## std.dataframe — columnar data frames (phase 1: eager, CSV, in memory)

A `DataFrame` is named columns of equal length (R's `data.frame` shape,
Arrow's columnar layout); each `Column` is a kind tag ("int", "float",
"str", "bool") plus the cells in the matching list. No nulls yet: an
empty CSV field makes its column a string column. Compiled with a program
that names any of these; works in the interpreter too (see
docs/design/dataframe.md for the benchmark and the phased plan).

Expressions are `DfExpr` trees: `column("name")`, arithmetic operators
(`+ - * / % & |`, both sides `DfExpr`), comparisons as methods
(`.eq .ne .lt .le .gt .ge`, taking a `DfExpr`), literals via `lit_i` /
`lit_f` / `lit_s` / `lit_b`, aggregations as methods (`.sum()`, `.mean()`,
`.count()`, `.min()`, `.max()`) named with `.alias("...")`.

- `read_df(path: str, only: list[str] = []) -> DataFrame throws IoError, ValueError` —
  a CSV file with a header row; each column's type is inferred (int, then
  float, else str). With `only`, just those columns are parsed and built
  (column pruning at the scan); the text is parsed in chunks over the
  task pool
- `write_df(df: DataFrame, path: str) -> none throws IoError`
- `DataFrame.height: int`, `.names: list[str]`, `.cols: list[Column]`,
  `.schema() -> list[str]`, `.column(name) -> Option[Column]` (`None`
  for a missing name: `df.column("x").unwrap()`, or `match`)
- `Column.kind: str`, `.len()`, `.cell(i) -> str`, `.floats() ->
  list[float] throws ValueError` (int or float cells), `.texts() ->
  list[str]`, `.take(idx)`, `.slice(lo, hi)`
- verbs (all return a new frame): `.filter(e)`, `.select(exprs)`,
  `.with_column(name, e)`, `.agg(keys, exprs)` (group_by + summarise in
  one), `.sort(by, descending)`, `.head(n)`, `.join(other, on, "inner")`,
  `.drop_columns(names)` (not `drop`: that name is a destructor)
- `print(df)` shows the first 10 rows as a table

Arithmetic: int op int is int (`/` is float division), mixed numeric is
float, str `+` concatenates, comparisons yield bool. Errors are declared:
a missing column or a type mismatch raises `ValueError`, a bad CSV file
is `IoError`.

## std.parquet — parquet files for std.dataframe

Compiled programs only (patc links the parquet shim; the interpreter
raises `IoError`).

- `read_parquet(path: str) -> DataFrame throws IoError, ValueError` —
  int64/int32 to int, float64/float32 to float, utf8/binary to str, bool
  to bool; a null or another Arrow type raises `ValueError`
- `write_parquet(df: DataFrame, path: str) throws IoError` — the
  columns at the view's rows, snappy, row groups of 1M rows

## std.plot — scientific figures, SVG and PNG

Pure pat: the same files from the interpreter and every compiled mode.
The gallery (`docs/plot/index.md`, generated by `docs/plot/gallery.pat`)
shows every plot with its code; the design is `docs/design/plot.md`.

```pat
from std.plot import Figure

var fig = Figure(900, 600)  # pixels
var ax = fig.add_axes()  # the caller's axes
ax.scatter(xs, ys, color_by = groups, label = "group")
ax.set_title("Expression")
ax.set_xlabel("length")
ax.set_scale(x = "log")
fig.attach(ax)  # moved into the figure: attach after drawing
fig.savefig("out.svg")  # or .png (raises IoError, ValueError)

var grid = fig.subplots(2, 2)  # a fresh grid of axes, row-major
grid[0][0].hist(vals)
# ... draw on each cell, then move every cell in, in reading order:
for row in move grid:
    for a in move row:
        fig.attach(a)
```

- `Figure(width, height)`: `.add_axes() -> Axes`, `.subplots(rows,
  cols) -> list[list[Axes]]`, `.attach(a: own Axes)`, `.set_theme("bw" |
  "grey" | "minimal" | "classic")`, `.set_palette("hue" | "okabe" |
  "tab10")`, fields `base` (font size, 14.0) and `scale` (PNG pixels per
  figure pixel, 2.0), `.savefig(path) throws IoError, ValueError`,
  `.svg() -> str throws ValueError` (the SVG text `savefig` writes).
  `savefig` raises `ValueError` when no axes is attached, or more than
  the grid has cells.
- Colors are packed `0xRRGGBB` ints; a layer left without `color` takes
  the palette's next. `colormap(name) -> list[int]` gives a colormap's
  256 colors (`"viridis"`, `"magma"`, `"inferno"`, `"plasma"`, `"rdbu"`,
  `"gray"`).
- `Axes` layers, each a method appending a `Layer` to `ax.layers` (the
  docstrings give every keyword):
  - lines and points: `line`, `scatter` (`color_by` groups; above 20k
    points it bins), `errorbar`, `ribbon`, `regplot` (least squares with
    its band), `hexbin`, `axhline`, `axvline`
  - distributions: `hist`, `density`, `ridges`, `box`, `violin`,
    `compare(a, b)` (a significance bracket between two categories)
  - categories: `bar` (`groups`, `position = "dodge" | "stack" | "fill"`, `err`),
    `waterfall`, `dotplot`
  - matrices: `heat` (optional row / column clustering), `corr`
  - omics: `ma_plot`, `volcano`, `manhattan`, `qq`, `pcoa` (with
    `pcoa_from_dist(dm, k)`), `tree` (a `PhyloTree`), `upset`, `venn`,
    `alluvial`
  - clinical: `km` (Kaplan-Meier with risk table and log-rank p),
    `forest`, `swimmer`, `roc`, `radar`
- `Axes` settings: `set_title`, `set_subtitle`, `set_xlabel`,
  `set_ylabel`, `set_scale(x, y)` (`"linear"` or `"log"`), `set_xlim`,
  `set_ylim`, `show_legend(position)` (`"right"`, `"none"`, or inside:
  `"topright"`, `"topleft"`, `"bottomright"`, `"bottomleft"`).

## std.stats — statistics, compositional transforms, distances

Each function computes what its reference computes (R 4.6 first, then
vegan / GUniFrac / scipy), checked on 276 recorded cases
(tests/stats_expected.txt from tools/stats_refs.R; examples/stats.pat).
Values come in as lists; a data frame's column hands its cells over
with `floats()` / `texts()`, and `std.dataframe` runs whole analyses
(below). Design: docs/design/stats.md.

- Descriptive: `mean`, `variance` and `sd` (n - 1), `median`,
  `quantile(xs, p, kind = 7)` (R's types 1-9), `iqr`, `mad` (x 1.4826),
  `rank` (ties averaged), `cor(a, b, method)` (`"pearson"`,
  `"spearman"`, `"kendall"` tau-b).
- Distributions, R's names and tails (`lower = false` for the upper
  tail, computed directly): `dnorm pnorm qnorm pt qt pchisq qchisq pf qf
  pbeta qbeta pgamma dbinom pbinom dpois ppois dhyper phyper`.
- Tests return a `TestResult` (`statistic`, `p`, `df`, `df2`,
  `estimate`, `lo`, `hi`, `method`, `alternative`); `alternative` is
  `"two-sided"`, `"less"` or `"greater"`:
  `t_test` (Welch by default, Student, one-sample, paired),
  `wilcoxon_test` (rank-sum or signed-rank; exact below 50 values with
  ties as R 4.6, Hodges-Lehmann estimate and interval),
  `kruskal_test`, `anova_oneway` (F, or Welch), `fisher_test` (2 x 2
  with the conditional MLE odds ratio and interval; r x c by
  enumeration), `chisq_test` (Yates on 2 x 2), `chisq_gof`,
  `binom_test` (Clopper-Pearson), `cor_test`, `ks_test` (exact below
  m n = 10000, ties included), `permanova` (adonis2, one factor;
  seeded permutations, complete enumeration below 5040).
- `p_adjust(ps, method)`: `"BH"`, `"BY"`, `"bonferroni"`, `"holm"`,
  `"hochberg"`.
- Compositional: `closure`, `clr(row, pseudocount = 0.5)`, `alr(row,
  ref_part)`, `ilr` (pivot coordinates), `rarefy(counts, depth, seed)`.
- Distances: `distance(a, b, metric)` and `dist_matrix(rows, metric)`
  for `"euclidean" "manhattan" "chebyshev" "minkowski" "cosine"
  "bray_curtis" "jaccard" "ruzicka" "canberra" "hellinger" "chord"
  "jensen_shannon" "aitchison"`; `unifrac(a, b, tree, tips, weighted,
  normalized)` on a `PhyloTree` from `newick(text)`.
- Diversity: `observed`, `shannon`, `simpson`, `inv_simpson`, `chao1`,
  `pielou`.
- Ordination and clustering: `pcoa(dist, k) -> PCoA` (coords, var_pct,
  eigenvalues), `hclust(dist, method) -> Hclust` (`"average"`,
  `"complete"`, `"single"`, `"ward.D2"`), `cutree(h, k)`.
- Smoothing: `kde(xs, at, bw)`, `bw_nrd0`, `bw_nrd`.

In `std.dataframe` (frames in, frames out): `Column.floats()`,
`Column.texts()`; `df.describe(cols, by)`, `df.compare(value, group,
method, ref_group, adjust)`, `df.test_features(features, group, method,
adjust)` (the differential abundance table, sorted by p),
`df.fisher(a, b)`, `df.chisq(a, b)`, `df.cor(cols, method, adjust)`,
`df.p_adjust(col, method, into)`, `df.transform(cols, how)` (`"clr"`,
`"closure"`, `"hellinger"`), `df.dist(cols, metric)`, `df.alpha(cols,
index)`.

## std.datetime — dates, times and durations (Python's datetime)

Python's `datetime` module with Python's semantics and text, in pure
pat (runtime/std/datetime.pat: the same text in every mode), checked
line for line on 180 cases against Python
(tests/datetime_expected.txt from tools/datetime_refs.py;
examples/datetime.pat). Imported as `from std.datetime import
DateTime, TimeDelta, ...` (or named directly, as every stdlib name).

- Classes, constructed by their fields (by position or by name; the
  trailing ones default as Python's constructors do). The constructor
  stores the fields as given; `make_timedelta`, `make_date`,
  `make_time` and `make_datetime` check the ranges with Python's
  `ValueError` messages (`day 29 must be in range 1..28 for month 2 in
  year 2023`), and every operation returns checked, normalized values:
  - `TimeDelta(days, seconds, microseconds)`, normalized as Python's
    (`0 <= seconds < 86400`, `0 <= microseconds < 1000000`, the sign on
    the days, `|days| <= 999999999`); `make_timedelta(days, seconds,
    microseconds, milliseconds, minutes, hours, weeks)` (integers, in
    Python's order), `timedelta_from_seconds(x: float)` (to the
    microsecond, a tie to even).
  - `Date(year, month, day)` — the proleptic Gregorian calendar, years
    1 to 9999.
  - `Time(hour = 0, minute = 0, second = 0, microsecond = 0, offset =
    None)`.
  - `DateTime(year, month, day, hour = 0, minute = 0, second = 0,
    microsecond = 0, offset = None)`.
- A zone is a fixed UTC offset in seconds east, `offset: Option[int]`,
  strictly between -86400 and 86400: `None` is naive (Python's
  `tzinfo=None`), `Some(0)` is UTC (Python's `timezone.utc`),
  `Some(-18000)` is `timezone(timedelta(hours=-5))`. `utcoffset()`
  gives it as an `Option[TimeDelta]`, `is_aware()` tells.
- Text: `isoformat()` and `str(x)` are Python's —
  `2018-12-22T14:00:00+00:00` (`T` between date and time; `str` puts a
  space), microseconds as `.ffffff` only when not zero, an offset as
  `+01:00` (`+01:00:30` with seconds); `isoformat(sep, timespec)` on a
  `DateTime`, `isoformat(timespec)` on a `Time` (`"auto"`, `"hours"`,
  `"minutes"`, `"seconds"`, `"milliseconds"`, `"microseconds"`). A
  `TimeDelta` prints as Python's `str(timedelta)` (`1 day, 2:03:04`,
  `-1 day, 23:59:59` for minus one second, `0:00:00.000500`); `repr()`
  gives `datetime.timedelta(days=-1, seconds=86399)`.
- Parsing: `date_fromisoformat`, `time_fromisoformat`,
  `datetime_fromisoformat` read what Python 3.11+'s `fromisoformat`
  reads (`YYYY-MM-DD`, `YYYYMMDD`, ISO week dates `2021-W01-1`;
  `HH[:MM[:SS[.f...]]]` with `,` or `.` and up to six digits kept, the
  basic forms without colons, `Z` or `±HH[:MM[:SS]]`; any one character
  between date and time; `24:00` is the next day's midnight) and raise
  Python's `ValueError` messages (`Invalid isoformat string:
  '2023-01'`, or the field's range message).
- Arithmetic, as Python: `TimeDelta` `+ - unary- * int`, `abs()`,
  `total_seconds()`, `total_microseconds()`; `Date + TimeDelta` (its
  whole days), `Date - Date -> TimeDelta`; `DateTime + TimeDelta` (the
  offset kept), `DateTime - DateTime -> TimeDelta` (two aware values in
  UTC). A class has one `-`: the difference of two values. A duration
  is subtracted with `minus(delta)` or by adding its negation
  (`dt + (-delta)`), Python's `dt - delta`. A result outside years
  1..9999 or beyond 999999999 days panics (Python's OverflowError).
- Comparisons: `==` and the four orderings on all four classes (`Eq`,
  `Ord`); aware values compare as instants in UTC (`16:00+02:00 ==
  14:00+00:00`). A naive and an aware value are never `==`, and ordering
  or subtracting them panics (Python's TypeError), as in Python.
- Calendar: `toordinal()`, `date_fromordinal(n)`, `weekday()` (Monday
  0), `isoweekday()` (Monday 1), `isocalendar() -> (int, int, int)`,
  `date_fromisocalendar(year, week, day)`; `replace(year = ..., ...)`
  (a field given as -1, the default, is kept) and `with_offset(offset)`
  (Python's `replace(tzinfo=...)`); `DateTime.date()`, `.time()`
  (naive), `.timetz()`, `datetime_combine(d, t)`,
  `astimezone(offset)`.
- Clock and timestamps: `timestamp() -> float` (POSIX seconds; a naive
  value is local time), `datetime_fromtimestamp(ts, offset = None)`
  (rounded to the microsecond, a tie to even; `None` gives naive local
  time), `datetime_now(offset = None)`, `date_today()`. Local time is the
  C library's (`local_utc_offset`, std.time); the wasm target has no
  time zones and runs in UTC.
- Not in it: named time zones (`zoneinfo`) and daylight-saving folds
  (`fold`), `strftime` / `strptime`, offsets with fractions of a second
  (parsing one raises `ValueError`), `date / time / datetime` minimum
  and maximum constants, hashing (a value as a dict key or in a set
  compares structurally).

## std.crypto — hashes, MACs, password hashing, base64, randomness

Bytes are `list[uint8]`, Python's `bytes`; a `str` carries UTF-8 text
(the interpreter keeps strings as Rust strings, and `ptr.to_str` there
panics on bytes that are not UTF-8). Text goes to bytes with `encode_utf8(s)` (Python's
`s.encode()`) and back with `decode_utf8(b)` (Python's `b.decode()`;
`ValueError` on bytes that are not UTF-8). Each function gives the
bytes its Python reference gives, checked on the cases of
examples/crypto.pat (tests/crypto_expected.txt from
tools/crypto_refs.py: Python 3.15, argon2-cffi 25, RFC 9106's tags).
Pure pat, the hot loops over `ptr` memory: the same bytes in the
interpreter and every compiled mode, wasm included.

- Hashes: `sha256(data) -> list[uint8]` (32 bytes), `sha256_hex(data)
  -> str`; `blake2b(data, digest_size = 64, key = [])` (RFC 7693; 1 to
  64 bytes of digest, a key of up to 64 bytes makes it a MAC).
- `hmac_sha256(key, msg) -> list[uint8]` (RFC 2104; JWT's HS256).
- `compare_digest(a, b) -> bool` — equal bytes, in a time that depends
  on the lengths only (`hmac.compare_digest`); compare MACs and tags
  with it.
- Argon2 (RFC 9106, version 0x13; the lanes are computed one after the
  other, the tag is the RFC's):
  - `argon2(kind, password, salt, time_cost = 3, memory_kib = 65536,
    parallelism = 4, hash_len = 32, secret = [], data = []) ->
    list[uint8]` — the raw tag (`hash_secret_raw`); `kind` is
    `"argon2id"`, `"argon2i"` or `"argon2d"`; `ValueError` for a salt
    under 8 bytes, a hash under 4, under 8 KiB of memory per lane
  - `argon2id_hash(password: str, salt = [], ...) -> str` — the PHC
    string `$argon2id$v=19$m=65536,t=3,p=4$<salt>$<tag>` (salt and tag
    in base64 without padding), pwdlib's and argon2-cffi's format; an
    empty salt is 16 bytes of `random_bytes`
  - `argon2_verify(password: str, phc: str) -> bool` — true when the
    password gives the hash's tag (any of the three variants, version
    19), compared in constant time; false otherwise, a malformed
    string included. pwdlib's default hash (64 MiB, t = 3, p = 4)
    verifies in 0.1 s compiled with `--release` (Apple M2 Pro)
- Base64 (RFC 4648), encoders to `str`, decoders to `list[uint8]`
  (`ValueError` on a bad text):
  - `b64encode` / `b64decode` — Python's: the decoder skips bytes
    outside the alphabet and `=` inside the data, and requires the
    padding of a last partial quantum (`"YQ"` is an error, `"YQ=="`
    is `a`)
  - `urlsafe_b64encode` / `urlsafe_b64decode` — `-` and `_` (the
    decoder reads `+` and `/` as well); the padding is optional, as
    Python 3.15's
  - `b64encode_nopad`, `urlsafe_b64encode_nopad` (JWT's base64url, the
    PHC format's base64) and `b64decode_nopad`,
    `urlsafe_b64decode_nopad` — with or without the padding (PyJWT's
    `base64url_decode`)
- `hexlify(data) -> str` (lowercase), `unhexlify(s) -> list[uint8]`
  (either case; `ValueError` for an odd length or a non-digit).
- `random_bytes(n) -> list[uint8]` — from the operating system (C's
  `getentropy`; WASI's random source on wasm): salts, keys, tokens.

## std.gpu — GPU compute through wgpu (Phase 10)

Portable GPU access over the `wgpu` Rust crate (Vulkan, Metal, DX12; no
CUDA), through the shim in runtime/gpu-shim — a library exposing the
`pat_gpu_*` C interface, built on demand and cached in target/: a
static archive patc links into a compiled program, a shared library
`pat run` and `pat test` load into the process for the JIT. Unlike wgpu-native's C API it enables wgpu's experimental
features, so cooperative matrices (tensor cores) work where the adapter
has them (Apple GPUs from the M1: 8 x 8 float32 and float16; NVIDIA,
RDNA3+ through Vulkan: 16 x 16). The shim is the unsafe core; the
Pat shell (runtime/std/gpu.pat) is safe: ownership and the error
channel are enforced there. Compiled with a program that names any of
these, compiled or run by the JIT; the interpreter (`--interp`) and
the wasm target do not support std.gpu.

- `gpu() -> Device throws GpuError` — the default device (the
  high-performance adapter). `Device.info() -> str` is the adapter's
  description; the device is released on drop.
- `gpu_buffer[T](dev: Device, n: int) -> GpuBuffer[T] throws GpuError` —
  a buffer of `n` elements of `T` (a fixed-width numeric; `float64` is
  absent from WGSL and not allowed). Annotate the binding so T is
  concrete at the call — the element width is computed from T there:
  `var b: GpuBuffer[float32] = gpu_buffer(dev, n)`. Freed on drop.
- `GpuBuffer[T].write(xs: list[T]) throws GpuError` — write the list's
  elements (its length must be the buffer's); `.read() -> list[T]
  throws GpuError` reads them back (through a temporary readback
  buffer: a storage buffer is never mapped). `.len() -> int`.
- `kernel(dev: Device, wgsl: str, entry: str) -> Kernel throws GpuError` —
  compile a WGSL compute shader and the pipeline for its `@compute`
  entry point; a WGSL error is a `GpuError` carrying the diagnostic.
- `dispatch[T](k: Kernel, bufs: var list[GpuBuffer[T]], x: int, y: int,
  z: int) throws GpuError` — run the kernel over the buffers (bound
  0..n-1 as storage) with (x, y, z) workgroups. The buffers are a `var`
  borrow: no CPU read of a buffer while a kernel may write it.
- `dev.batch() -> GpuBatch throws GpuError` — a command batch: dispatches
  and copies recorded, then submitted together with one wait (where
  `dispatch` submits and waits for each kernel):
  - `b.run(k, args: list[GpuArg], params: list[uint32], x, y, z)` —
    record a dispatch: the buffers bound 0..n-1 as storage, then the
    parameter words (shapes, flags, `f32_bits(x)` floats) as one more
    storage buffer of `u32` at binding n when there are any. Buffers of
    different element types go in one dispatch: `buf.arg()` is a
    buffer's `GpuArg`.
  - `b.copy(src, src_off, dst, dst_off, nbytes)` — record a copy
    (offsets and size in bytes, multiples of 4).
  - `b.submit()` — run what was recorded and wait; the batch records
    anew. A batch's buffers must outlive its submit; read them after it.
  - `b.commit()` — run what was recorded without waiting; the batch
    records anew. The GPU runs batches in order, so a later batch sees an
    earlier one's results; a buffer read or a `submit` waits for every
    committed batch. A command's error surfaces at the next submit or
    read.
- `GpuBuffer[T].write_array(a: ndarray[T, 1])` /
  `.read_array() -> ndarray[T, 1]` — one copy from or into the array's
  memory; `.write_at(offset, xs)` writes a list from element `offset`.
- `f32_bits(x: float) -> uint32` — x's float32 bits, a parameter word
  (WGSL: `bitcast<f32>(p[i])`); `f32_from_bits(u: uint32) -> float32` its
  inverse (in a kernel, `bitcast<f32>`).
- `GpuError` is a builtin declared error (like `IoError`): no adapter or
  device, a WGSL error, a failed dispatch — all `throws GpuError`,
  catchable with `try`/`except`.

### Kernels in pat (level 2)

- `@kernel def name(a: GpuBuffer[T], ..., id: simd[int, 4])` — a compute
  kernel written in pat. The checker restricts it: parameters are
  `GpuBuffer[T]` (T a fixed-width numeric; no `float`/`bfloat16` —
  absent from WGSL; `float16` is `f16`) and at most one invocation id
  `simd[int, 4]` (or `simd[uint32, 4]`); the result is `none`; no
  `throws`, no type parameters, no allocation, no closures, no `unsafe`.
  A `GpuBuffer` is indexed (`buf[i]`) only inside a `@kernel` body.
- Ids, workgroup memory, barriers, the workgroup size: a
  `simd[int, 4]` parameter named `local_id` is the invocation's place in
  its workgroup (WGSL `local_invocation_id`), one named `group_id` the
  workgroup's (`workgroup_id`), any other name the global invocation id
  (at most one of each). A `Workgroup[T, N]` parameter is N elements of
  T shared by a workgroup's invocations (`var<workgroup>`, not a buffer
  binding), indexed and written in the body; it starts at zero (the
  emitted kernel opens with every invocation clearing a strided share,
  then a barrier: the pipelines are created without wgpu's zeroing,
  which one invocation does alone); `workgroup_barrier()` is
  `workgroupBarrier()`. `@kernel(WorkgroupSize[X, Y, Z])` sets the workgroup size
  (default 64 x 1 x 1). In a kernel `int(x)` and `float(x)` are `i32` and
  `f32` conversions. examples/gpu/tiled_matmul.pat is a tiled matrix
  product in pat.
- The kernel is lowered from its MIR to WGSL (src/mir_wgsl.rs);
  `<name>__wgsl() -> str` returns the source, so
  `kernel(dev, add__wgsl(), "add")` compiles it. The kernel's `FuncDef`
  is not compiled for the CPU.
- Semantics pinned for kernels: pat `int` is `i32` and `float` is `f32`
  in a kernel (WGSL has no 64-bit types); integer arithmetic wraps (like
  simd lanes — the one place pat's arithmetic does not panic); division
  by zero traps, as in WGSL. `len(buf)` in a kernel is WGSL's
  `arrayLength`. Loops are `for i in range(lo, hi)` or `while`; `break`
  and `continue` work; a ternary is WGSL's `select`; `simd(...)` builds
  a `vec4` and `v.sum()` is `dot(v, vec4(1))`; fixed-width conversions
  (`float32(x)`) are WGSL conversions. A kernel's `GpuBuffer` may be
  `float16` (WGSL `f16`, emitted with `enable f16;`).
- Functions in a kernel: std.math's (`exp`, `log`, `sqrt`, `tanh`,
  `floor`, `fma`, ...) on any float type, `float32` and `float16`
  included (the result of the arguments' type), `abs`, `min` and `max`
  of two values, and `f32_from_bits(u)` (WGSL's `bitcast<f32>`: a
  float parameter word); each is WGSL's builtin of the name. A buffer
  the kernel never writes is bound read-only (`var<storage, read>`).

### Cooperative matrices in pat (level 3)

- `CoopMat[M, N, T, Role]` — a cooperative matrix in a `@kernel` body
  only. M and N are compile-time sizes (square 8x8 or 16x16 — the shapes
  naga's WGSL spells), T is `float16` or `float32`, and Role is `A`, `B`
  or `C` (`matrix_a` / `matrix_b` / `accumulator`). Which shapes a device
  actually has is validated by wgpu at kernel compile: a miss is a
  `GpuError`, not a crash.
- `coop_mat()` — the zero matrix; its type comes from the annotation
  (`var acc: CoopMat[16, 16, float16, C] = coop_mat()`).
- `coop_load(buf, offset, stride) -> CoopMat[M, N, T, Role]` — read a
  matrix from a `GpuBuffer[T]` or a `Workgroup[T, N]` array (T
  matching): element (i, j) is `buf[offset + i * stride + j]`; M, N,
  Role from the annotation. Lowers to WGSL `coopLoad<coop_matMxN<T, R>>(&buf[offset],
  stride)`.
- `coop_load_t(buf, offset, stride) -> CoopMat[M, N, T, Role]` — the
  transpose: element (i, j) is `buf[offset + j * stride + i]` (a block
  of a matrix stored transposed, read as is). Lowers to `coopLoadT`
  (Metal: `simdgroup_load` with its transpose flag).
- `coop_mul_add(a, b, c) -> CoopMat[M, N, T, C]` — `c + a * b` on the
  tensor cores; a is `CoopMat[M, K, T, A]`, b `CoopMat[K, N, T, B]`,
  c `CoopMat[M, N, T, C]` (checked). Lowers to `coopMultiplyAdd`.
- `coop_store(buf, offset, stride, m)` — write m back to the buffer or
  the workgroup array. Fragments loaded straight from the buffers
  (`coop_load` / `coop_load_t`, no workgroup memory, no barrier) are the
  fast path, about 4 TFLOPS on an M2 Pro against 1.4 for tiles staged in
  workgroup memory; the staged tiles serve a matrix's edges (zeros past
  them): patorch's matrix products (src/gpu.pat, `k_matmul_coop*`).
  Lowers to `coopStore(m, &buf[offset], stride)`.
- The emitter adds `enable f16;` / `enable wgpu_cooperative_matrix;`
  when needed and sizes the workgroup to the matrix (an MxM coopmat
  runs in an MxM workgroup). On the host, f16 buffer contents are
  carried as `uint16` bit patterns (`ptr[float16]` is not supported in
  the compiled modes yet); the kernel binds the same bytes as
  `array<f16>`.

## Errors

- `trait Error: def message(self) -> str` — required for `raise`
- the builtin error types, by channel ([types.md, What `try`
  catches](types.md#what-try-catches)): the declared errors `IoError`,
  `ValueError` (raised, listed in `throws`, caught); the faults
  `RuntimeError`, `IndexError`, `KeyError`, `AssertError`, `TypeError`,
  `NameError`, `AttributeError`, `PoisonError`, `ImportError` (panics
  only)
