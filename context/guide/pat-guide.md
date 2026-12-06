# pat for Python and Rust programmers

pat reads like Python (indentation, `def`, f-strings, comprehensions,
`try`/`except`) and checks like Rust (static types, ownership, no
garbage collector, `Option`/`Result`). This guide lists what you need to
write correct pat and, above all, what your Python or Rust habits would
get wrong. Everything here is checked against the compiler. A program is
one file, built with `patc sol.pat -o sol --release`.

## The rules that bite most often

1. Every module, function, method, class, enum and trait has a
   **docstring**. A missing one is a compile error.
2. `'x'` (one character in single quotes) is a `char`, not a `str`:
   write `" ".join(xs)`, compare `s[0] == 'a'`, and write strings in
   double quotes.
3. Integer `/` truncates toward zero and `%` takes the dividend's sign;
   **there is no `//`**. `int / int` stays an `int`: write
   `float(a) / float(b)` for a fraction.
4. A plain `x = ...` binding is immutable; `var x = ...` can be rebound
   and mutated. Parameters must be annotated; a parameter is read-only
   unless typed `var T`.
5. `d.get(k)`, `xs.get(i)`, `s.parse_int()`, `s.parse_float()` and
   `xs.pop()` return an `Option`. `?` works on a `Result` only.
6. Storing a non-`Copy` value (list, dict, set, tuple, class instance)
   into a container, field or return value **moves** it: write
   `move x` or `x.clone()` when the checker asks.
7. Inside an f-string's braces, use no double quote and no `//`. Compute
   into a local first: `sep = ", ".join(xs)` then `f"[{sep}]"`.
8. To exit with a status, call `exit(code)` (it flushes stdout and
   stderr). Never declare C functions (`extern "C"`, `fflush`).
9. Slices take no negative bounds: `s[-3:]` is the whole string. Write
   `s[len(s) - 3:]`. A negative *index* works: `xs[-1]` is the last
   element.
10. `print` prints lists, tuples and bools in pat's own form (`[a, b]`,
    `true`), not Python's (`['a', 'b']`, `True`): build output text
    yourself with f-strings and `join`.

## Program shape

```pat
"""Sum the integers on stdin, one per line; exit 2 on a bad line."""

def parse_line(text: str, n: int) -> int:
    """Read one integer.

    text: the line.
    n: its number, from 1.
    returns: the value.
    """
    match text.trim().parse_int():
        case Some(v):
            return v
        case None:
            eprint(f"line {n}: not an integer: '{text}'")
            exit(2)
    return 0

def main() throws IoError:
    """Read stdin and print the total.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var total = 0
    for i, line in enumerate(lines, 1):
        total += parse_line(line, i)
    print(total)
```

- The module docstring comes first. Top-level statements are for
  constants (`LIMIT = 100`, ALL_CAPS) and definitions; the work happens
  in `main()`, which the runtime calls (there is no
  `if __name__ == "__main__"`).
- **Docstring template.** A summary line, then one `name: meaning` line
  per parameter (never `self`), `returns:` when there is a result, and
  `throws Type:` per declared error; classes list their fields, enums
  their variants. A summary-only docstring compiles (with warnings).
  `main()` with no result and no `throws` needs only the summary.
- **Exit status.** A normal end is status 0; an uncaught declared error
  prints `error: Type: message` on stderr and exits 1; a panic prints
  `panic: ...` and exits 1. `exit(code)` ends the program at once from
  any function, flushing every stream first. `def main() -> int` (no
  `throws`) returns its status. A `main` that returns `int` *and*
  declares `throws` exits 0 in compiled builds whatever it returns:
  use `exit(code)` there.
- `-> none` or no return type for a function that returns nothing
  (`-> None` is an error: `None` is the empty `Option`).
- Every prelude and stdlib name (`print`, `sorted`, `sqrt`, `pi`,
  `read_file`, `open`) is available with no import.
- Nested functions are allowed; lambdas are one expression
  (`lambda x: x * 2`).

## Bindings and types

| Python / Rust | pat |
|---|---|
| `x = 1; x = 2` | `var x = 1` then `x = 2` (a plain `x = 1` cannot be rebound or mutated) |
| `xs = []` | `var xs: list[int] = []` (an empty collection needs an annotation or a later use that pins it) |
| `a, b = b, a + b` | no tuple assignment: `var c = a + b`, `a = b`, `b = c` |
| `a, b = pair` | `a = pair[0]`, `b = pair[1]`, or `for a, b in pairs:`, or `match pair: case (a, b): ...` |
| `True`, `False`, `None` | `true`, `false`; `None` is the empty `Option`; `none` is the unit value |
| `def f(x):` | `def f(x: int) -> int:` (parameters annotated; the return type may be inferred) |
| `fn f(v: &mut Vec<i64>)` | `def f(v: var list[int]):`, called `f(xs)` with `xs` a `var` binding |
| `x: i32` | `int` is 64-bit; `float` is 64-bit; `int32`, `uint8`, `float32` exist |
| `isinstance`, `hash`, `ord`, `chr`, `input`, `divmod`, `pow` | not available (see below for each replacement) |

Types: `int`, `float`, `bool`, `char`, `str`, `list[T]`, `dict[K, V]`,
`set[T]`, tuples `(int, str)` (also `tuple[int, str]`), `Option[T]`,
`Result[T, E]`, function types `fn(int) -> int`. A loop variable is a
fresh binding each pass; a binding inside a loop body (`v = ...`) is new
each iteration.

**Numbers.** A literal takes the type the context expects; otherwise
`19` is an `int` and `19.5` a `float`. Write float literals as floats:
`var x: float = 0` and `[0, 1.5]` are errors, write `0.0` and
`[0.0, 1.5]`. Convert with `float(n)`, `int(x)` (truncates toward
zero), `round(x)` (an `int`, ties to even), `round(x, 2)`.

## Integer semantics

| Expression | pat | Python |
|---|---|---|
| `-7 / 2` | `-3` (truncates, an `int`) | `-3.5` |
| `7 / 2` | `3` | `3.5` |
| `-7 % 2` | `-1` (sign of the dividend, as C and Rust) | `1` |
| `7 // 2` | syntax error: there is no `//` | `3` |
| `2 ** 10` | `1024`; `10 ** -1` panics | `1024`; `0.1` |
| `9223372036854775807 + 1` | panic `RuntimeError: integer overflow` | big int |

- For a non-negative `a` and positive `b`, `a / b` and `a % b` are
  Python's `//` and `%`. For floor division with a negative operand:

  ```pat
  a = -7
  b = 2
  q = a / b
  floor_q = q - 1 if a % b != 0 and (a < 0) != (b < 0) else q
  floor_r = a - floor_q * b
  print(floor_q, floor_r)  # -4 1
  ```

- Every integer operation is checked: overflow and division by zero
  panic. `a.wrapping_add(b)`, `wrapping_sub`, `wrapping_mul`,
  `wrapping_neg()` keep the low 64 bits (hashes);
  `a.checked_add(b)`, `checked_sub`, `checked_mul`, `checked_div`,
  `checked_mod` return `Option[int]`.
- Floats follow IEEE 754 and never panic (`1.0 / 0.0` is `inf`).
  `sqrt`, `floor`, `ceil`, `log`, `exp`, `fabs`, `isnan`, `pi`, `inf`
  take and give `float` (`sqrt(float(n))`; `int(floor(x))`).
- A mean: `float(sum(xs)) / float(len(xs))`; `sum(xs) / len(xs)` on a
  `list[int]` is an integer division.
- Bits: `& | ^ ~ << >>` as in Python.

## Strings and chars

`str` is immutable UTF-8 and `Copy` (assigning or storing one never
moves it). Indexing and `len` count characters; `s[i]` and `for c in s`
give `char`s.

| Python | pat |
|---|---|
| `s.strip()` | `s.trim()` (no `lstrip`/`rstrip`) |
| `s.startswith(p)`, `s.endswith(p)` | `s.starts_with(p)`, `s.ends_with(p)` |
| `s.split()` | `[w for w in s.split(" ") if w != ""]` (`split` always takes a separator string; no maxsplit) |
| `s.split(",")` | `s.split(",")` (empty fields kept: `"a,,b"` gives 3 parts) |
| `", ".join(xs)` | `", ".join(xs)`, `xs: list[str]`; join chars with `"".join([str(c) for c in cs])` |
| `sub in s` | `sub in s` or `s.contains(sub)` |
| `s.find(sub)` | `s.find(sub)`: a byte offset, `-1` if absent (equal to the index for ASCII) |
| `s.lower()`, `s.upper()`, `s.replace(a, b)` | the same (ASCII letters only for case) |
| `s[::-1]` | `s.reversed()` |
| `s[-3:]` | `s[len(s) - 3:]` (a negative slice bound counts as 0) |
| `"-" * n` | `format("", f"-<{n}")` or `"".join(["-" for _ in range(n)])` (no `*` on strings or lists) |
| `int(s)` on bad text raises | `s.parse_int()` gives `Option[int]` (accepts blanks around, a sign); `int(s)` panics on bad text |
| `float(s)` | `s.parse_float()` gives `Option[float]` |
| `str(42)`, `str(c)` | the same; `f"{x}"` is usually shorter |
| `c.isdigit()`, `c.isalpha()` | `c >= '0' and c <= '9'`, `(c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z')` |
| `ord(c)`, `chr(n)` | `int(c)`, `char(n)` |
| `list(s)` | `list(s)` gives `list[char]` |
| `s.count(x)`, `s.index(x)`, `s.zfill(n)`, `s.ljust(n)` | none: a loop, `s.find(x)`, `f"{n:05d}"`, `f"{s:<10}"` |

`+` between any mix of `str` and `char` gives a `str`. Build a string
in a loop with `var out = ""` and `out += piece`.

```pat
word = "Hello"
var letters = 0
for c in word:
    if (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z'):
        letters += 1
first = word[0]  # a char
print(letters, first == 'H', int(first), char(72), str(first) + "i")
# 5 true 72 H Hi
```

## Formatting

f-strings take Python's format-spec mini-language, checked at compile
time: `[[fill]align][sign][#][0][width][,|_][.precision][type]`.

```pat
x = 3.14159
n = 1234567
name = "ab"
print(f"{x:.2f}|{x:8.3f}|{n:,}|{n:>10}|{name:<5}|{name:^6}|{0.256:.1%}")
# 3.14|   3.142|1,234,567|   1234567|ab   |  ab  |25.6%
print(f"{n:08d}|{255:#x}|{x:.3e}|{-5:+d}|{7:03}|{2.5:.0f}|{1234.5:,.2f}")
# 01234567|0xff|3.142e+00|-5|007|2|1,234.50
width = 7
print(format(x, ".1f"), format(42, f">{width}"), format("s", "*^5"))
# 3.1      42 **s**
print(f"{{braces}} {name}!")
# {braces} ab!
```

- `format(x, spec)` applies a spec at run time: the way to a computed
  width (`{x:{w}}` nested specs are not supported).
- Rounding is Python's (exact value, correctly rounded:
  `f"{0.125:.2f}"` is `0.12`; `round(2.675, 2)` is `2.67`).
- No `%` formatting and no `str.format`.
- Inside `{...}`: no `"` and no `//`. A single-quoted multi-character
  string works (`{'NESW'[h]}`), but a local variable is clearer.
- `print(a, b)` separates with one space and ends the line; it takes no
  `end=` or `sep=`. Print a float with `print(x)` as Python does
  (`0.1 + 0.2` prints `0.30000000000000004`; `1e16` prints
  `10000000000000000.0`, where Python writes `1e+16`).

## Input and output

```pat
lines = open("/dev/stdin", "r")?.lines()?  # list[str], newlines removed
text = read_file("/dev/stdin")?  # the whole input, one str
```

- `lines()` gives the lines without their `\n` and no trailing empty
  element. `text.split("\n")` on input ending in `\n` has a final `""`.
- `for line in f` over `var f = open("/dev/stdin", "r")?` reads one line
  per pass, in constant memory.
- `read_line()` returns `Result[str, IoError]` and gives `""` both for
  an empty line and at end of input. Use it only when the input says how
  many lines follow; to read until the end, use `lines()`.
- `open`, `read_file` return a `Result`: `?` needs the function to
  declare `throws IoError` (as `main() throws IoError:`), or take the
  value with `.unwrap()`, `.expect("msg")` or `.unwrap_or(default)`.
- `print` writes stdout, `eprint` stderr. stdout is flushed at the end,
  at `exit(code)`, and before each `eprint`.

## Collections

```pat
var xs = [3, 1, 2]
xs.append(4)
last = xs.pop()  # Some(4): pop returns an Option
xs.extend([5, 6])
xs.sort()  # in place, ascending; no key argument
print(xs, len(xs), xs[0], xs[-1], xs[1:3], xs.get(10), 2 in xs)
# [1, 2, 3, 5, 6] 5 1 6 [2, 3] None true
var counts: dict[str, int] = {}
for w in ["b", "a", "b"]:
    counts.set(w, counts.get(w).unwrap_or(0) + 1)
counts["z"] = 1  # insert or replace
counts["z"] += 4  # the key must exist
removed = counts.remove("z")  # Some(5)
print(counts, counts["b"], "a" in counts, counts.get("q"), removed)
# {b: 2, a: 1} 2 true None Some(5)
for k, v in counts.items():
    print(k, v)
var seen: set[int] = set()
seen.add(3)
print(3 in seen, len(seen), seen.remove(3))
# true 1 true
var grid = [[0 for _ in range(3)] for _ in range(2)]
grid[1][2] = 7
print(grid)
# [[0, 0, 0], [0, 0, 7]]
```

- **list**: `append`, `extend(other)` (owned: a fresh list,
  `move ys` or `ys.clone()`), `pop() -> Option`, `get(i) -> Option`,
  `sort()`, `swap(i, j)`, `contains(v)`, `clear()`, `map(f)`,
  `filter(f)`, `fold(init, f)`, `clone()`, `xs[i:j]` (a copy). There is
  no `insert`, `remove`, `index`, `count`, `reverse`, `copy`: use a
  comprehension, a loop, or `range(len(xs) - 1, -1, -1)` for reverse
  order. `a + b` on lists is an error: `a.extend(b.clone())`. No `*`
  replication: `[0 for _ in range(n)]`. `xs[i]` out of range panics.
- **dict**: `d[k] = v` or `d.set(k, v)`; `d.get(k) -> Option[V]` (no
  default argument: `.unwrap_or(d)`); `d[k]` panics with `KeyError` when
  absent; `k in d`; `remove(k) -> Option[V]`; `keys()`, `values()`,
  `items()` (lists, in insertion order); `len(d)`. No `setdefault`,
  `pop`, `defaultdict`, `Counter`.
- **set**: `{1, 2}`, `set()`, `set(xs)`; `add`, `remove(v) -> bool`,
  `v in s`, `len`. No `|`, `&`, `union`, `intersection`: loop or use a
  comprehension.
- **tuple**: `t[0]`; unpack in `for a, b in ...` and `match`. Tuples
  compare lexicographically (`Ord`) and hash when their elements do:
  they are the sort keys and composite dict keys
  (`dict[(str, int), int]`). Tuples are **not** `Copy`: storing a named
  tuple moves it (`.clone()` to keep it).
- **Comprehensions**: `[f(x) for x in xs if p(x)]`,
  `{k: v for k, v in d.items()}`; one `for` per comprehension, nest them
  for 2D.
- **Builtins**: `len`, `range(a, b, step)` (also `a..b`),
  `enumerate(xs, 1)`, `zip(xs, ys)`, `sorted(xs, key = f, reverse =
  true)` (stable), `min`, `max` (`key = f`, `default = d`), `sum`,
  `any`, `all`, `abs`, `list(it)`, `set(it)`. There is no `reversed`.
- **Sorting** a list of class instances with `sorted(xs, key = ...)`
  needs the class to be `Clone`: put `@clone` on it.

```pat
counts = {"b": 2, "a": 2, "c": 5}
ranked = sorted(counts.items(), key = lambda kv: (-kv[1], kv[0]))
for kv in ranked:
    print(f"{kv[0]} {kv[1]}")
# c 5 / a 2 / b 2
names = sorted(counts.keys(), key = lambda k: (-counts[k], k))
print(" ".join(names), max(counts.values()), sorted([3, 1, 2], reverse = true))
# c a b 5 [3, 2, 1]
```

## Ownership: what a Python programmer trips on

`int`, `float`, `bool`, `char`, `str` (and `@copy` classes) are `Copy`:
assigning or passing them copies. Everything else (lists, dicts, sets,
tuples, class instances) has one owner.

- `ys = xs` (a list) makes `ys` a read-only **borrow** of `xs`, not a
  second name for a mutable list: mutating `xs` while `ys` is still used
  is an error. Take a copy with `ys = xs.clone()`.
- **Storing moves.** `rows.append(row)`, `d.set(k, v)`, `Some(v)`,
  `Pair(a, b)`, `return v`: an owned local moves in, and a later use of
  it is "use of moved value". Storing a *part* of something else
  (`out.append(rows[0])`, `return xs[0]` for a list of lists) is "would
  share it": write `.clone()`. Strings and numbers are exempt (`Copy`).
- **Mutating in place through containers works**: `d[k].append(x)`,
  `grid[i][j] = v`, `people[i].age += 1`, `accounts[name].deposit(5)`.
  Binding the element first (`var l = d[k]`, then `l.append(x)`) is an
  error: `l` is a shared borrow.
- **Arguments are evaluated before the call borrows its receiver**:
  `st.append(st[len(st) - 1])` and `d.set(k, d.get(k).unwrap() + 1)`
  are fine. But every argument that reads a collection keeps reading it
  until the call: `print(st, st.pop())` is an error; pop first, then
  print.
- **Parameters.** `def f(xs: list[int])` borrows read-only (calling
  `xs.append` there is an error). `def f(xs: var list[int])` may mutate
  the caller's list (the argument must be a `var` binding or a place in
  one, such as `d["k"]`). `def f(x: own Item)` takes ownership (`f(move
  item)`). Return new values owned: build a local and `return` it.
- **Loops.** `for x in xs` borrows each element. `for x in move xs`
  hands each element over (then `out.append(x)` moves without a copy).
- **Methods.** `def m(self)` reads; `def m(var self)` mutates and needs
  a `var` receiver (`var acc = Account(...)`).

```pat
var rows: list[list[int]] = []
var row = [1, 2]
rows.append(move row)  # row is gone now
row = [3]  # a var binding may take a new value
rows.append(row.clone())  # row stays usable
rows[0].append(9)
copy = rows[1].clone()
print(rows, row, copy)
# [[1, 2, 9], [3]] [3] [3]
```

## Option, Result and errors

| Need | pat |
|---|---|
| maybe-absent value | `Option[T]`: `Some(v)`, `None` |
| fallible operation | `Result[T, E]`: `Ok(v)`, `Err(e)` |
| take the value or panic | `.unwrap()`, `.expect("msg")` (both kinds) |
| default | `.unwrap_or(d)` (both kinds: `read_line().unwrap_or("")`) |
| test | `.is_some()`, `.is_none()`, `.is_ok()`, `.is_err()` |
| transform | `.map(f)`, `.and_then(f)`; `Result.map_err(f)` |
| branch | `match r: case Ok(v): ... case Err(e): ...` |
| propagate an `Err` | `r?`: raises the error; the function declares `throws E` |
| an `Option` in a `throws` function | `?` does not apply: `match`, or `is_none()` then `raise` |

There is no `if let`: use `match` (cases `Some(v)` / `None`).

**Two error channels.** *Declared errors* (`IoError`, `ValueError`, or
your class implementing `Error`) are raised with `raise`, listed in the
function's `throws` clause, and caught with `try`/`except`. A `raise`
or `?` whose type the function neither declares nor catches is a
compile error. *Panics* (`IndexError`, `KeyError`, overflow, division by
zero, `unwrap()` on `None`/`Err`, `assert`, `panic("msg")`) cannot be
caught by any `try`: avoid them with `get`, `parse_int`, `checked_*`,
`in`.

```pat
"""Errors: a custom type, raise, try/except, the try-expression."""

class BadField:
    """A field that does not parse.

    field: its text.
    """
    field: str

    @trait(Error)
    def message(self) -> str:
        """The report.

        returns: the description.
        """
        return f"bad field '{self.field}'"

def parse_pair(text: str) -> (int, int) throws BadField, ValueError:
    """Parse `a,b`.

    text: the input.
    returns: the two numbers.
    throws BadField: a number does not parse.
    throws ValueError: not two fields.
    """
    parts = text.split(",")
    if len(parts) != 2:
        raise ValueError(f"expected 2 fields in '{text}'")
    var nums: list[int] = []
    for p in parts:
        match p.trim().parse_int():
            case Some(v):
                nums.append(v)
            case None:
                raise BadField(p)
    return (nums[0], nums[1])

def main():
    """Try three inputs."""
    for text in ["3, 4", "3;4", "x,4"]:
        try:
            p = parse_pair(text)
            print(p[0] * p[1])
        except BadField as e:
            print("bad:", e.message())
        except ValueError as e:
            print("value:", e.message())
    n = try parse_pair("1,x")[0] except -1
    print(n)
# 12 / value: expected 2 fields in '3;4' / bad: bad field 'x' / -1
```

- An error class is a class with `@trait(Error) def message(self) -> str`.
  `ValueError("text")` is built in; `e.message()` is its text
  (`print(e)` shows `ValueError("text")`).
- `try ... except E as e: ... else: ... finally: ...` as in Python;
  bare `except:` catches every declared error.
- `x = try f() except fallback` is an expression;
  `try f() except ValueError then 0` catches one type. Bind it to a
  local (`n = try ...`), then use the local: passed straight to `print`
  it shows `none` in compiled builds.
- A `match` expression's arms are expressions: `raise` and `return`
  belong in a `match` *statement* or an `if`.
- A lambda's `raise` counts against its enclosing function's `throws`,
  and a raising lambda cannot leave that function: pass a named
  function instead.

## Classes, enums, traits, generics

```pat
"""A class, an enum, a trait and a generic function."""

trait Priced:
    """Something with a price in cents."""
    def cents(self) -> int

@clone
class Item:
    """A shop item.

    name: its label.
    unit: its unit price in cents.
    qty: how many.
    """
    name: str
    unit: int
    qty: int = 1

    def add(var self, n: int):
        """Add stock.

        n: how many more.
        """
        self.qty += n

    @trait(Priced)
    def cents(self) -> int:
        """The line total.

        returns: unit price times quantity.
        """
        return self.unit * self.qty

    @trait(Display)
    def fmt(self) -> str:
        """How print and f-strings show it.

        returns: `name x qty`.
        """
        return f"{self.name} x{self.qty}"

enum Discount:
    """A price reduction.

    Percent: a percentage off.
    Flat: cents off.
    NoDiscount: none.
    """
    Percent(int)
    Flat(int)
    NoDiscount

def total[T: Priced](xs: list[T], d: Discount) -> int:
    """The total after the discount.

    xs: the priced things.
    d: the discount.
    returns: cents.
    """
    var t = 0
    for x in xs:
        t += x.cents()
    return match d:
        case Percent(p): t - t * p / 100
        case Flat(c): max(t - c, 0)
        case NoDiscount: t

def main():
    """Build a basket."""
    var pen = Item("pen", 150)
    pen.add(2)
    var basket = [pen, Item(name = "pad", unit = 400, qty = 2)]
    basket[1].qty += 1
    print(basket[0], total(basket, Percent(10)), total(basket, NoDiscount))
    for it in sorted(basket, key = lambda it: -it.cents()):
        print(f"{it.name:<4} {it.cents():>5}")
# pen x3 1485 1650 / pad   1200 / pen    450
```

- A class declares typed fields; the constructor takes them by position
  or by name (`Item("pen", 150)`, `Item(name = "pad", unit = 400)`);
  fields with defaults may be omitted. There is no `__init__`, no
  inheritance, no `@staticmethod` or `@classmethod`: write a module-level function
  `def make_item(...) -> Item` for a custom constructor.
- `self.field` reads; assigning a field needs `var self` (or a `var`
  binding outside the class).
- A trait is implemented **inside the class body**: each method marked
  `@trait(Name)`. There is no `impl` block. A trait method declaration
  in the trait has no body.
- `@trait(Display) def fmt(self) -> str` sets how `print` and f-strings
  show the value; without it a class prints as `Item(name = pen, ...)`.
- Generics: `def f[T: Bound](x: T)`, several bounds `T: Ord + Clone`.
  There are no trait objects: a list holds one type. For a list of
  different kinds, use an `enum` with payloads.
- Enum variants are used **bare**: `Percent(10)`, `NoDiscount`,
  `case Flat(c):`, never `Discount.Flat(c)`.
- `match` patterns: literals (`case 'A':`, `case "add":`, `case 0:`),
  variants with bindings, tuples (`case (0, y):`), `_`, guards
  (`case Some(n) if n > 3:`). There are no or-patterns (`case 'a' |
  'b'`): write separate cases or an `if`. A bare name in a case binds a
  variable (it does not compare with a constant).
- Operators on your class: `@trait(Add) operator +(self, other: T) -> T`,
  `@trait(Eq) operator ==`, `@trait(Ord)` (all four of `< > <= >=`).

## Iterators and generators

A module-level function declared `-> Iterator[T]` that contains `yield`
is a generator. Consume it with `for`, `list(g)`, `sum(g)`, a
comprehension, or `next()` on a `var` binding (`Option[T]`, `None` at
the end). `yield` is a statement (no `yield from`, no `send`).

```pat
"""A generator."""

def evens(limit: int) -> Iterator[int]:
    """The even numbers below a limit.

    limit: the bound, excluded.
    returns: 0, 2, 4, ...
    """
    var n = 0
    while n < limit:
        yield n
        n += 2

def main():
    """Consume it three ways."""
    for e in evens(5):
        print(e)
    print(list(evens(9)), sum(evens(9)))
    var g = evens(100)
    print(g.next(), g.next())
# 0 / 2 / 4 / [0, 2, 4, 6, 8] 20 / Some(0) Some(2)
```

A class with `def next(var self) -> Option[T]` is an iterator too:
`for x in it` calls it until `None` (the iterator must be a `var`
binding).

## Checker messages and their fixes

| Message (abridged) | Fix |
|---|---|
| `function f has no docstring` / `the module has no docstring` | add a `"""..."""` first line to it |
| `cannot assign to immutable binding x` / `cannot call mutating method append on immutable binding` | declare it `var x = ...` |
| `cannot call mutating method ... on a shared borrow of xs` | a parameter: type it `var T`; a local bound to a part (`l = d[k]`): call `d[k].append(...)` directly |
| `use of moved value x` | `.clone()` it where it was stored, or stop using it |
| `storing a part of rows in ... would share it` | store `rows[i].clone()` |
| `cannot mutably borrow xs: it is already borrowed by ys` | the borrow `ys = xs` is still used later: clone, or finish with `ys` first |
| `cannot mutably borrow st: it is already borrowed by a call` | split `print(st, st.pop())` into two statements |
| `char has no attribute or method join` | `" ".join(...)`: double quotes |
| `type mismatch: expected char, found str` | compare a `char` with `'a'`, not `"a"` (or use `str(c)`) |
| `type mismatch: expected float, found int` | write `0.0`, or convert with `float(n)` |
| `` `?` on non-Result value of type Option `` | `match`, `.unwrap_or(d)`, or `is_none()` then `raise` |
| `raise/? can raise E but the function declares throws nothing` | add `throws E` to the function (and `throws E: ...` to its docstring), or wrap in `try` |
| `expected an expression` at `//`; in an f-string, `bad f-string interpolation` or `expected ')'` | no `//` (use `/` with the sign rule); no `"` and no `//` inside `{...}`: use a local |
| `` `str` has no attribute or method `strip` `` (or `startswith`, `isdigit`) | `trim`, `starts_with`, char comparisons |
| `no operator * for str and int` / `for list[int] and int` | `format("", f"-<{n}")`, a comprehension |
| `type P does not satisfy the bound T: Clone` (in `sorted`) | put `@clone` on class `P` |
| `` `type` has no attribute or method `Num` `` | write the variant bare: `Num(4)` |
| `print takes no keyword argument (end=)` | build the line, then print it once |
| `the type of none is none; None is the empty Option` | `-> none` or no return type |
| `function parameters must be annotated` | `def f(x: int)` |
