# pat ownership and borrowing

Every value has exactly one owner. There is no garbage collector. The borrow
checker enforces the rules at compile time; borrows have zero runtime cost.

## 1. Ownership

- A value is created by: a literal, a constructor/class/enum expression, a
  function call, a comprehension, or a `move` transfer.
- The binding that creates a value owns it.
- When the owning block ends, the value is dropped (its `drop(own self)` runs,
  if defined). Drop order within a block: reverse declaration order.
- Drops also run during exception unwinding.
- `del x` drops the value early; the binding becomes unusable.

## 2. Assignment

`x = expr`:

| `expr` form | Result |
|---|---|
| literal / call / constructor / comprehension | `x` owns the new value |
| `y` where `y: Copy` | `x` gets a copy (the scalars, `str`, `@copy` classes) |
| `y` where `y` is not `Copy` | `x` is a **shared borrow** of `y`'s value; `y` stays owner |
| `y.f`, `y[i]` (not `Copy`) | `x` is a shared borrow of `y`: a part belongs to its owner |
| `move y` | ownership transfers to `x`; `y` is moved (later use = error) |
| `y.clone()` | `x` owns the clone: a deep copy |

`var x = ...` declares a **mutable binding**: it can be rebound and, if it owns
its value, mutated in place (`x.append(...)`, `x.field = ...`). A plain
`x = ...` binding is immutable: no rebinding, no mutation.

### Storing a value

A value stored in an **owned slot** — a constructor or variant argument
(`Pair(a, b)`, `Some(x)`), a container literal's element, `append`,
`add`, `set`, `l[i] = v`, `a.f = v`, a returned value — must be owned:

- a fresh value (a literal, a call, an operator, a comprehension), a
  `Copy` value, `move x`, or `x.clone()`;
- an owned local: storing it moves it (a later use is a use of a moved
  value).

A borrowed name, a part of a value (`p.items`, `rows[0]`) or a borrowed
result would then have two owners; storing one is a compile error that
suggests `move` or `.clone()`. A move inside a loop is an error unless
the body binds the name again before the iteration ends (the next
iteration would use the moved value).

`.clone()` is a deep copy for every `Clone` type: lists, tuples, dict
values, class fields (`@clone`) and enum payloads are copied element by
element; a `Copy` value is itself.

To take the parts of an owned value without copying them, match the
moved value: `match move self: case Pair(a, b): return Pair(b, a)`. The
bindings of a match own what they bind when the match owns its subject
(`move x`, a call's result) and borrow it otherwise. A `for` loop's
variable over non-`Copy` elements borrows each element (it stays in the
list); over `move xs` the loop takes the list and the variable owns each
element in turn, so storing it moves it: `for x in move xs:
out.append(x)` hands every element over without a copy, and `for xs in
move xss: for x in move xs:` does it for a list of lists. `for x in
move f()` does it for a call's result (the loop holds it, unnamed).
A mutator that stores its arguments evaluates them before it borrows
its receiver mutably, as Rust's two-phase borrows: `st.append(st[i])`
(an `int` element, `Copy`) and `d.set(k, d.get(k).unwrap() + 1)` are
accepted; what it stores follows the rules above (`xs.append(xs[0])` of
a list element is the sharing error; `xs.append(xs[0].clone())` stores
a copy).

`l.swap(i, j)` exchanges two elements in place; `xs.extend(move ys)`
moves a list's elements onto another, `xs.pop()` the last one out.

## 3. Borrows

- **Shared borrow** (a parameter `T`, a `-> ref T` result): read-only. Any number may coexist.
- **Mutable borrow** (a parameter `var T`): read-write. At most one; no shared borrows
  of the same value while it is live.
- A borrow's lifetime ends at its **last use** (non-lexical lifetimes), not
  at the end of the block.
- Shared borrows are created implicitly by: assigning a non-`Copy` value,
  passing an owned value to a parameter, calling a `self` method.
- Mutable borrows are created by: passing a `var` binding to a `var`
  parameter, calling a `var self` method on a `var` binding.

Compile errors (each with a span and a suggested fix):

- mutating through a shared borrow
- a second mutable borrow while one is live
- mutating or moving a value while it is borrowed
- using a moved value

## 4. Function calls

| Parameter type | Argument | Effect |
|---|---|---|
| `T` | any place | shared reborrow; caller keeps ownership |
| `var T` | a `var` binding (or field of one) | mutable reborrow |
| `own T` | a name | move; caller cannot use it afterwards |
| any, `T: Copy` | any | copy |

- A call borrows the place each argument names, for the call's
  duration: a binding, or a path of fields of one (`s.a`, `s.a.x`). Two
  fields of one binding are two places: `mv(s.a, s.b)` with both
  parameters `var` is accepted, and so is `push(s.a, len(s.b))`. A place
  conflicts with itself and with the places containing it: `push(s.a,
  len(s.a))` and `push(s.a, size(s))` are the usual borrow errors
  (`cannot use s.a: it is mutably borrowed`). An index ends a path:
  `xs[i]` borrows the whole of `xs` (one element is not told from
  another). Every argument a call reads holds its borrow until the
  call, a builtin's (`print`, a keyword argument) as a parameter's: in
  `print(u, u.remove(7))` the first argument reads `u` when `print`
  runs, so mutating `u` in a later argument is the usual borrow error.
  A value read whole first is no borrow: `print(len(u), u.remove(7))`,
  an `int` element, an f-string.

- A `var T` parameter is the caller's place for the call: its methods,
  its fields and an assignment to it all reach that place. In
  `def reset(xs: var list[int]): xs = []` the caller's list is replaced;
  in `def fail(r: var Result[int, str]): r = Err("broken")` the caller's
  result becomes the error. This holds whatever the place (a binding, a
  field, a list's element, the caller's own `var` parameter) and however
  the function is called (by name, as a function value, as a method);
  `var self` is the receiver's place the same way (`self = P(0, 0)`
  replaces it). The value an assignment replaces is dropped then. The
  value assigned is stored: an owned binding moves into the place, a
  part of another value is given as `.clone()`. A parameter without
  `var` cannot be assigned.

- A return type without `ref` is owned. Returning a local moves it out.
  Returning a borrowed parameter from an owned-returning function requires
  `move param` or `.clone()`.
- **`-> ref T` returns a borrow** (elided lifetimes — nothing to name).
  Which owner it borrows from is fixed by the signature's shape:
  - a method: the result borrows from `self`;
  - otherwise: the result borrows from **every** parameter but `own`
    (several parameters: all of them — conservative, never wrong). A
    `Copy` parameter is included: in a `-> ref T` function it is a
    borrow, not a copy (elsewhere the two are indistinguishable).
  Inside the body, the returned value must be one of those parameters, a
  place inside one (`xs[0]`, `self.items[i]`), a binding that borrows one,
  or a `ref`-returning call on them; a local or a temporary is a compile
  error (it does not outlive the call). At the call site `var f = first(xs)`
  is a shared borrow of `xs` (and of every other borrowed argument), ending at
  `f`'s last use: moving, deleting or mutating `xs` before that is the usual
  borrow error, naming the borrower (`cannot move xs: it is borrowed by f`).
  Mutable borrowed returns are not in v1; a `ref` result cannot be
  assigned through.

## 5. Methods

- `def m(self)` — `self` is a shared borrow of the receiver.
- `def m(var self)` — mutable borrow; the receiver must be a `var` binding.
- `def m(own self)` — consumes the receiver (move).
- `def drop(own self)` — destructor, run at end of owning scope and during
  unwinding.

## 5b. Privacy and construction

A class field declared `private` is visible only inside its defining
module (the file): reads, writes and constructor arguments for it are
compile errors elsewhere ("field `f` of `C` is private"). Compiler-
generated code (the Display/clone bodies) is exempt. In a single-file
program everything is one module, so `private` is documentation there;
in the REPL all snippets are one module.

A module-level binding declared `private` (`private SEED: uint32 =
939820`, `private var cache = ...`) is likewise module-local: `from m
import x` and `m.x` on it are compile errors ("name `x` of module `m`
is private"), while the defining module uses it unqualified. `private`
only appears at the top level — inside a function body it is an error
("`private` is only for module-level bindings").

Rules:

- A `private` field must declare a default (`private model: str =
  "unknown"`) — the default positional constructor always initializes
  every field, and outside the module private fields are not arguments.
- Public fields come before private ones (declaration order), because
  the public constructor takes the public fields, in order.
- Field defaults: `name: T = expr` on any field; the expression is
  type-checked against the field's type and evaluated at each
  construction (it cannot reference other fields). The default positional
  constructor takes the public fields in order; trailing fields with
  defaults may be omitted.
- The default constructor takes the public fields only, outside the
  defining module. Passing a private field (positionally beyond the
  public count, or by keyword) is an error that lists the class's
  factories: "help: construct `Car` with: new_car (car.pat:12)".
- `@constructor(C)` decorates a module-level function in `C`'s module;
  it must return `C` or `Result[C, E]` (a constructor builds the class —
  anything else is a plain function, possibly returning a tuple). Several
  per class are allowed; all are listed in construction errors. A
  factory sets private fields by assignment after construction
  (`var c = Car(owner); c.model = m; return c`), which the module
  permits.

```pat
class Car:
    """A car.

    owner: the owner.
    model: the model (private, defaulted).
    """
    owner: str
    private model: str = "unknown"

@constructor(Car)
def new_car(model: str, owner: str) -> Car:
    """Build a car with an explicit model.

    model: the model.
    owner: the owner.
    returns: the car.
    """
    var c = Car(owner)
    c.model = model
    return c
```

From another module: `Car("ada")` works (`model` defaulted);
`car.model` and `Car("ada", "Sport")` are compile errors naming
`new_car`.

## 6. `with` (RAII)

```pat
with conn = db.connect():
    ...
```

`conn` owns the resource and is dropped at the end of the `with` block, even
if an exception is raised. Desugars to a scope + `try/finally` + drop.
`with var x = ...` for resources that need mutation.

If the bound expression is a `Result[T, E]`, the `with` binds the `Ok` value
and an `Err` raises at the `with` (like Python's `open` raising on failure):

```pat
with var f = open("data.txt", "r"):   # f: File; an IoError raises here
    ...
```

## 7. Closures

- `lambda x: ...` captures by shared borrow by default.
- `move lambda x: ...` captures by move (ownership transfers into the
  closure).
- Closures created in a `for` loop capture **per iteration** (each iteration
  captures a fresh value) — Python's late-binding gotcha does not exist.
- v1: closures capture shared borrows or owned values; no mutable captures.

## 8. Shared ownership and interior mutability (escape hatches)

- `Arc[T]` — shared ownership, atomic refcount; `Send + Sync` if
  `T: Send + Sync`.
- `Rc[T]` — shared ownership, single-threaded.
- `Mutex[T]` / `RwLock[T]` — interior mutability: mutation through a shared
  borrow, synchronized at runtime. A task that panics while holding a
  `Mutex`, or an `RwLock` for writing, leaves it **poisoned**: its value
  may be half-updated, so a later `lock()`, `read()` or `write()` panics
  with `PoisonError: a task panicked while holding the lock`. The lock
  is released when the panic unwinds (a waiting task gets the panic,
  not a hang). A task that panics while reading an `RwLock` leaves it
  usable.
- Cycles through `Arc`/`Rc` leak (same tradeoff as Rust); documented, not
  fixed in v1.

## 9. Raw pointers and FFI

- `ptr[T]` — non-owning, not `Send`/`Sync`; dereferencing requires `unsafe`.
- `own ptr[T]` — owning; freed on drop. Only create from pat's allocator or
  from a C function whose contract transfers ownership (wrapped once in the
  stdlib).
- Rule: whoever allocates, deallocates. Never mix allocators.
- `extern "C"` blocks declare C functions; a call to one must be inside
  an `unsafe` block (compile error otherwise); wrap them in safe APIs
  (unsafe core, safe shell).
- **FFI-safe types** — the only types that cross the C boundary, in
  `extern` declarations and `export def` signatures: `int` (C `int64_t` /
  `long`), `float` (`double`), `bool`, `str` / `ref str` (`const char*`,
  NUL-terminated; a returned C string is copied), `ptr[T]` (`void*`),
  `own ptr[T]` (ownership crosses: an `own ptr` result is freed on drop,
  an `own ptr` argument is released to C), and `none` (`void`). Anything
  else is a compile error. The fixed-width types cross at their C
  widths: `int8` .. `int32` and `uint8` .. `uint32` (`int8_t` ..
  `uint32_t`: `fn abs(x: int32) -> int32`), `uint64` (`uint64_t`),
  `float32` (`float`); `float16` and `bfloat16` do not cross. A result
  has the declared type in the program (`abs(-3)` is an `int32`).
  Variadic C functions (`printf`) are not supported.
- `export def` emits a C-ABI symbol of the function's name (its pat body
  keeps the `name__pat` symbol); an exported function cannot declare
  `throws` (C has no error channel). `patc --lib -o libx.a` (static) or
  `-o libx.so` / `.dylib` (shared) builds a library a C program links
  (a static library leaves the runtime's own libraries to that link:
  `-lm -lz`); the first exported call runs the program's registrations. `patc --link
  name` adds `-lname` to the link of an executable.
- `patc --pymodule -o name.so` builds a CPython extension module `name`
  whose functions are the `export def`s: a generated C shim parses the
  Python arguments (`int` ↔ Python int, `float` ↔ float, `bool` ↔ bool,
  `str` ↔ str, `ptr[T]` ↔ an int address, a `none` result ↔ Python's `None`;
  a fixed-width integer ↔ Python int, checked against its width — a
  value outside it raises `OverflowError`; `float32` ↔ float),
  calls the C-ABI export and converts the result; the pat docstring is
  the Python `__doc__`. Needs `python3-config` (the headers) at build
  time; libpython is resolved when Python imports the module.
- The interpreter resolves `extern` functions in its own process (libc,
  libm) with `dlsym` and calls them through a register-shaped shim (up to
  6 integer-class and 4 floating-point arguments); a symbol from another
  library is a runtime error there — compile the program instead.

## 10. Concurrency

- Spawned work (`spawn`, `spawn_blocking`, `par_map`) may reach a
  global — directly or through the functions it calls — only if the
  global is not `var`, or is an `Arc`, a `Mutex`, an `RwLock`, a
  `Channel` or an `Atomic`: a task mutating a `var` global would race
  with its spawner.
- `spawn f(args)` evaluates `f`'s arguments when it spawns, and the
  task holds their values: `spawn total(b.xs)` then `b.xs = []` leaves
  the task its list. A task bound to a name shares the non-`Copy`
  values its call reads until the name's last use (its `join`): `var t
  = spawn total(xs)` borrows `xs`, so mutating or moving `xs` before
  `t.join()` is the usual borrow error, naming `t`. A task stored in a
  container or a field — `ts.append(spawn total(xs))`, `var ts = [spawn
  total(xs)]`, `b.t = spawn total(xs)`, a named task moved in with
  `ts.append(move t)` — hands its borrows to the binding holding the
  container (`ts`, `b`), until that binding's last use.
- `spawn` (and `spawn_blocking`) requires every enclosing value the
  spawned expression uses to be `Send`; `par_map` requires the elements
  and the worker's captures to be. The checker enforces it: `x is not
  Send (Rc[...]): spawned work cannot use it on another thread`.
- `Send` is an auto trait: plain data, `str`, collections, `Option`,
  `Result`, tuples, tasks and futures of `Send` values, `Arc`, `Mutex`,
  `RwLock` and `Channel` of `Send` values, `Atomic`, functions, files
  and error values are `Send`; a class or enum is `Send` iff all its
  fields / payloads are; `Rc`, the lock guards and `ptr[T]` are not.
  (`Sync` is not modelled in v1: sharing goes through `Arc[Mutex[T]]`
  / `Arc[RwLock[T]]`, a `Channel` or an `Atomic`.) A channel's items
  cross between tasks: `send`, `recv` and `try_recv` on a channel of
  items that are not `Send` are a compile error.
- A class decorated `@send` is `Send` when its other fields are: its
  `ptr[T]` fields cross threads with it. The decorator states that what
  they point to may be read from several threads at once — memory no
  thread writes, such as a file mapped read-only — and the author
  answers for it as for an `unsafe` block (reading through the pointers
  takes one).

  ```pat
  @send
  class Index:
      words: ptr[uint64]

      # a read-only mapping, shared by the tasks
  ```

## 11. Memory at run time

The rules above are the language. This is how the compiled programs
keep them (`runtime/c/runtime.c`):

- Every value carries a count of its holders: the binding that owns it,
  every container slot that stores it (list items, fields, payloads,
  dict entries, closure captures, task arguments, globals) and the
  temporaries of the statement being evaluated. A borrowed parameter and
  `-> ref` result hold nothing: the checker proves their owner outlives
  them, so a borrow costs nothing at run time.
- A value is destroyed when its last holder lets go: its `drop(own
  self)` runs (a File closes, a lock guard unlocks, an `own ptr` is
  freed), then its contents are released in declaration order (list
  items first to last, fields in declaration order, a dict's keys and
  values entry by entry), then its memory is freed. A statement's
  temporaries are released as soon as their consumer is done with
  them.
- The owner's scope end is therefore the usual moment of a drop, and
  the only one when nothing else holds the value. A value stored into a
  container lives as long as the container; the container's drop drops
  it. A binding to a place (`e = xs[0]`, `n = p.name`) is a borrow of
  the owner, like `x = y`: it never drops the element.
- Counts are atomic once the program has started a thread (the task
  pool), and plain integers before: no value can be shared between
  threads until there are several. A library (`patc --lib`,
  `--pymodule`) counts atomically from the start. Values shared between
  tasks (`Arc`) are reclaimed by whichever thread lets go last. Cycles (`Arc`/`Rc` referring to
  each other) are not reclaimed (§8).
- The MIR interpreter (`pat run`) follows the same rule through the
  Rust reference counts of its values: a scope end drops a value only
  if the scope was its last holder, and drops a container's contents
  with it — so the three modes print the same drops in the same order.
- `int`, `float`, `bool` and `char` are register values in the
  compiled code wherever the checker knows the static type: a literal,
  a local, a parameter or result declared with the type, arithmetic,
  comparisons, conditions, a `for i in range(...)` or `for i in a..b`
  counter (a counted loop; no range is built). A scalar is boxed where it
  enters a dynamic context — a container, a field, a payload, a
  generic or untyped parameter, a method call, printing — and taken
  out of its box where it comes back and its static type says it is a
  scalar. A function with scalar parameters or result is called with
  them in registers; its trampoline (for method dispatch, function
  values, tasks) converts from the boxed calling convention.
- A class instance stores a field declared with a scalar type as the
  raw payload, no box; a list whose element type is scalar
  (`list[int]`, `list[float]`, `list[bool]`, `list[char]`)
  stores its elements the same way, 8 bytes each, and so do a `dict`'s
  scalar keys or values and a `set`'s scalar elements; `none`, `true`
  and `false` are immortal singletons. A method call on a receiver whose class the checker knows
  is a direct call to the method; a builtin method on a known `list`,
  `dict`, `set`, `str`, `Option`, `Result` or `Task` is a direct call to
  its runtime helper. Neither allocates. A call through an `Arc` or a
  lock guard, or on a value of unknown type, dispatches at run time
  (the receiver's type decides, user methods first).
- `PAT_MEMSTATS=1` prints the live value counts per kind at exit (a
  kind whose count grows with the work is a leak) and the allocation
  counts per kind (what the compiled code boxes);
  `PAT_CFLAGS="-fsanitize=address -g"` builds the runtime under
  AddressSanitizer (spec/tooling.md).
