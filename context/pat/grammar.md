# pat grammar

Lexical structure and syntax in EBNF. Notation: `{...}` zero or more,
`[...]` optional, `|` alternation, terminals in double quotes.

## Lexical structure

- Source files are UTF-8 with the `.pat` extension.
- Comments start with `#` and run to end of line.
- **Indentation is significant.** A block is introduced by `:` followed by an
  indented suite; the suite ends at the matching DEDENT. Indentation uses
  spaces only (a tab used for indentation is a lexical error). The canonical
  width is 4 spaces, enforced by `patfmt`. Blank lines and comment-only lines
  do not affect indentation.
- Implicit line joining inside `(...)`, `[...]`, `{...}`; explicit joining
  with a trailing `\`.
- A suite is an indented block on the following lines, or one simple
  statement on the same line as the colon (`if x: return 1`); a
  compound statement always starts its own line. `patfmt` writes a
  one-line block as an indented block (the canonical form). `pass` is
  the empty statement.

### Keywords

```
and as assert async await break case continue def del elif else enum except
export extern false finally fn for from if import in lambda match move
mut none not operator or own panic pass private raise ref return spawn class
throws trait true try unsafe var while with yield
```

`private` marks a class field or a module-level binding visible only in
its own module (spec/ownership.md#5b); `ref` and `own` are reserved in v1
(only meaningful in type position; making them contextual is a possible
future relaxation).

`ref` and `own` are reserved in v1 (they are only meaningful in type
position; making them contextual is a possible future relaxation).
`var` declares a mutable binding (`var x = ...`) and, in a parameter,
a mutable borrow (`var T`, `var self`: the function may change the
caller's value, as Pascal's `var` parameters do; a parameter is never
rebound, so `var` never means a mutable local copy — write
`var m = n` in the body for that). A parameter is a shared borrow by
default, so `ref` appears only in a return type: `-> ref T` is a
borrowed result. `mut`, and a parameter's `ref T` / `var ref T`, are
earlier spellings, rejected with a pointer to the current one.

### Literals

- Integers: `42`, `1_000_000`, `0xFF`, `0b101`, `0o17`
- Floats: `3.14`, `1e-9`, `2.5_0`
- Strings: `'...'`, `"..."`, triple-quoted `'''...'''` / `"""..."""`,
  f-strings `f"...{expr}..."`, raw strings `r"..."`
- Chars: a single-quoted literal of exactly one character, `'a'`, `'\n'`.
  Every other quoted literal is a string. `patfmt`'s canonical style:
  single quotes for chars, double quotes for strings.
- Booleans: `true`, `false`; null: `none`
- Collections: `[1, 2]`, `(1, 2)`, `{1, 2}`, `{"k": v}`, `[]`, `()`, `{}`

## Syntax (EBNF)

### Module and statements

```
module        = { NEWLINE | stmt } ;

stmt          = simple_stmt NEWLINE | compound_stmt ;

simple_stmt   = binding
              | aug_assign
              | del_stmt
              | assert_stmt
              | "return" [expr]
              | "raise" expr
              | "yield" expr              (* in a generator: spec/types.md *)
              | panic_stmt
              | "break" | "continue" | "pass"
              | import_stmt
              | type_alias
              | expr_stmt ;

binding       = ["private"] ["var"] IDENT [":" type] "=" expr ;
type_alias    = "type" IDENT "=" type ;   (* a name for a type; `type(x)`
                                             stays the builtin's call *)
constraints   = "[" constraint { "," constraint } "]" ;
                (* after a type: `int[ge=1, le=100]`, `list[str][max_length=5]` *)
constraint    = ( "gt" | "ge" | "lt" | "le" | "multiple_of"
                | "min_length" | "max_length" | "pattern" )
                "=" ( ["-"] (INT | FLOAT) | STRING ) ;
aug_assign    = postfix_expr aug_op expr ;
aug_op        = "+=" | "-=" | "*=" | "/=" | "%=" | "**=" | "^=" | "&="
              | "|=" | "<<=" | ">>=" ;
del_stmt      = "del" IDENT ;
assert_stmt   = "assert" expr ["," expr] ;
panic_stmt    = "panic" "(" [expr] ")" ;   (* panic channel: uncatchable *)
expr_stmt     = expr ;

compound_stmt = func_def
              | class_def
              | enum_def
              | trait_def
              | export_def
              | if_stmt
              | while_stmt
              | for_stmt
              | with_stmt
              | try_stmt
              | match_stmt
              | extern_block
              | unsafe_block ;

suite         = NEWLINE INDENT { stmt } DEDENT
              | simple_stmt NEWLINE ;             (* a one-line block *)
```

`yield expr` makes the module-level function around it a generator,
declared `-> Iterator[T]` (spec/types.md, *Generators*):

```pat
def countdown(n: int) -> Iterator[int]:
    """n, n - 1, ... 1.

    n: the start.
    returns: the numbers.
    """
    var i = n
    while i > 0:
        yield i
        i -= 1
```

### Declarations

```
func_def      = ["async"] "def" IDENT ["[" type_params "]"] "(" [params] ")"
                ["->" ret_type] [throws_clause] ":" suite ;
throws_clause = "throws" type { "," type } ;
                (* declared error channel: the types that can escape via
                   `raise`/`?`; absent means no declared raises *)
params        = param { "," param } [","] ;
param         = self_param | IDENT [":" param_type] ["=" expr] ;
self_param    = ["var" | "own"] "self" ;
                (* `self` alone is a shared borrow of the receiver;
                   `self: Self` is the explicit annotated form *)
param_type    = type                    (* shared borrow; a copy if Copy *)
              | "var" type              (* mutable borrow *)
              | "own" type ;            (* move *)
ret_type      = type                    (* owned *)
              | "ref" type ;            (* borrow from the parameters / self *)
fn_type       = "fn" "(" [ type { "," type } ] ")" [ "throws" type { "," type } ] [ "->" type ] ;
                (* a function value's type; its throws clause comes before
                   the arrow, so `def f() -> fn(int) -> int throws E` keeps
                   `throws E` for f. In a parameter list, `, name:` after a
                   throws type starts the next parameter *)
type_params   = type_param { "," type_param } ;
type_param    = IDENT [":" type { "+" type }] ;   (* trait bounds; one scalar
                                                     type: a value parameter *)
type_arg      = type | ["-"] INT ;               (* an integer: a value
                                                     parameter's value *)

decorator     = "@" IDENT ["(" type ")"] NEWLINE ;
                (* `@constructor(C)` on a module-level `def` marks a factory
                   for class `C` — see ownership.md#privacy-and-construction *)
                (* `@copy`, `@clone` on classes; `@trait(Name)` on methods *)

class_def     = { decorator } "class" IDENT ["[" type_params "]"] ":" class_suite ;
class_suite   = NEWLINE INDENT [docstring] { field | method } DEDENT ;
field         = ["private"] IDENT ":" type [ "=" expr ] NEWLINE ;

enum_def      = "enum" IDENT ["[" type_params "]"] ":" enum_suite ;
enum_suite    = NEWLINE INDENT [docstring] { variant | method } DEDENT ;
variant       = IDENT ["(" [type { "," type }] ")"] NEWLINE ;

trait_def     = "trait" IDENT ["[" type_params "]"] ":" suite ;
                (* suite contains signatures only, no bodies *)
trait_item    = func_sig | operator_sig ;
func_sig      = "def" IDENT "(" [params] ")" ["->" ret_type] [throws_clause] NEWLINE ;
operator_sig  = "operator" op "(" [params] ")" ["->" ret_type] [throws_clause] NEWLINE ;

method        = { decorator } (func_def | operator_def) ;
                (* a `def` without `@trait` is an inherent method; an
                   `operator` must carry `@trait(Name)` *)
operator_def  = "operator" op "(" [params] ")" ["->" ret_type] [throws_clause] ":" suite ;
op            = "+" | "-" | "*" | "/" | "%" | "**" | "^" | "&" | "|" | "<<"
              | ">>" | "<" | ">" | "<=" | ">=" | "==" | "!=" | "[]" | "~" | "()" ;
                (* `operator -(self)`, with self alone, is the unary `Neg` *)

export_def    = "export" func_def ;
```

A trait is implemented inside the type's own body: a `def` or an
`operator` under `@trait(Name)` (spec/types.md §Traits).

### Control flow

```
if_stmt       = "if" expr ":" suite { "elif" expr ":" suite } ["else" ":" suite] ;
while_stmt    = "while" expr ":" suite ;
for_stmt      = "for" ["var"] target_list "in" expr ":" suite ;
target_list   = IDENT { "," IDENT } ;

with_stmt     = "with" with_item { "," with_item } ":" suite ;
with_item     = ["var"] IDENT "=" expr ;

try_stmt      = "try" ":" suite
                { "except" [type ["as" IDENT]] ":" suite }
                ["else" ":" suite]
                ["finally" ":" suite] ;

match_stmt    = "match" expr ":" NEWLINE INDENT
                { "case" pattern ["if" expr] ":" suite } DEDENT ;
pattern       = literal
              | "_"                                        (* wildcard *)
              | IDENT                                      (* unit variant, or binding *)
              | IDENT "(" [pattern { "," pattern }] ")"    (* variant/class *)
              | "(" pattern { "," pattern } ")" ;          (* tuple *)
```

A bare name is a unit variant when a variant of that name exists — the
prelude's (`None`), an enum's of the program (`case Red:`) — and a
binding otherwise, whatever its case: `case (benchtime, IntLoc1):` binds
both names.

`match` is exhaustiveness-checked: every variant must be covered or a `_`
case must be present. (The checker enforces it for a match expression,
below; for the statement it is not checked yet.)

A match expression gives the value of the first arm that matches: the
statement's form, each case's body one expression on its line, the
whole the last part of its statement (its block ends the statement's
line).

```
var code = match base:
    case 'A': 0
    case 'C': 1
    case 'G': 2
    case 'T': 3
    case _: -1
```

Its arms have one type (the expression's), and its cases cover every
value of the subject: an unguarded `_`, a name or a tuple of those, or,
for an enum, an `Option`, a `Result` or a `bool`, an unguarded case for
each variant (each of `true` and `false`). A case's body that is a block
or a statement is an error.

### Imports, FFI, unsafe

```
import_stmt   = "import" dotted ["as" IDENT]
              | "from" dotted "import" import_name { "," import_name } ;
                (* user modules are files: see spec/modules.md *)
import_name   = IDENT ["as" IDENT] ;
dotted        = IDENT { "." IDENT } ;

extern_block  = "extern" STRING ":" NEWLINE INDENT { extern_fn } DEDENT ;
extern_fn     = "fn" IDENT "(" [params] ")" ["->" ret_type] NEWLINE ;
                (* declaration only, no body; implicitly unsafe *)

unsafe_block  = "unsafe" ":" suite ;
```

### Expressions

Precedence follows Python, with one addition: `a..b` (`range_expr`)
binds between the comparisons and `|`, so `x in 0..n + 1` is
`x in (0..(n + 1))`. From loosest to tightest:

```
expr          = lambda_expr | try_expr | match_expr | cond_expr ;
match_expr    = "match" expr ":" NEWLINE INDENT
                { "case" pattern ["if" expr] ":" expr NEWLINE } DEDENT ;
                (* the last part of its statement; see Pattern matching *)
cond_expr     = or_expr [ "if" or_expr "else" expr ] ;
lambda_expr   = "lambda" [params] ":" expr ;
try_expr      = "try" or_expr "except" [ IDENT "then" ] expr ;
                (* `then` is a keyword only here, after the caught
                   error type; elsewhere it is a name. `try:` followed
                   by a colon opens a try statement instead *)

or_expr       = and_expr { "or" and_expr } ;
and_expr      = not_expr { "and" not_expr } ;
not_expr      = "not" not_expr | comparison ;
comparison    = range_expr { comp_op range_expr } ;
range_expr    = bit_or [".." bit_or] ;   (* `a..b` is `range(a, b)`; no chaining *)
comp_op       = "==" | "!=" | "<" | ">" | "<=" | ">=" | "in" | "not" "in" ;
bit_or        = bit_xor { "|" bit_xor } ;
bit_xor       = bit_and { "^" bit_and } ;
bit_and       = shift { "&" shift } ;
shift         = arith { ("<<" | ">>") arith } ;
arith         = term { ("+" | "-") term } ;
term          = factor { ("*" | "/" | "%") factor } ;
factor        = ("-" | "+" | "~") factor | power ;   (* `~x`: bitwise complement *)
power         = await_expr [ "**" factor ] ;        (* right-associative *)
await_expr    = "await" await_expr | spawn_expr ;
spawn_expr    = "spawn" postfix_expr | postfix_expr ;
postfix_expr  = primary { "(" [args] ")"
                        | "[" [expr] [":" [expr]] "]"
                        | "." IDENT
                        | "?" } ;              (* `expr?` — propagate Err *)
```

## Docstrings

A **docstring** is a string literal as the first statement of a suite. Every
module, function (including methods and `operator` definitions), `class`,
`enum`, and `trait` must have one — a missing docstring is a compile error
(the docstring lint), and `patfmt` inserts a placeholder and completes the
docstring against the signature (the template: summary, `name: meaning`
lines, `returns:`, `throws Type:` — see [spec/style.md](style.md)).

```pat
"""Module docstring."""

class Vec2:
    """A 2D vector."""
    x: float
    y: float

def total(prices: list[float]) -> float:
    """Sum a list of prices.

    prices: the prices.
    returns: their sum.
    """
    var sum = 0.0
    for p in prices:
        sum += p
    return sum
```

## Constructors

Calling a generic type constructs a value; type arguments are **inferred**
from the call arguments, and an empty collection takes its type from an
annotation or from a later use:

```pat
var p = Pair(1, "one")  # Pair[int, str], inferred
var ys: list[int] = []  # empty: the annotation pins the element type
var zs = []  # empty: pinned by a later use (zs.append(1))
```

There is no explicit `T[args](...)` constructor form (`list[int]()` is a
compile error pointing at the annotation): the annotation is the one way
to pin a type, and it is checked.

**Style:** prefer the literal form for non-empty collections — it is more
compact and hermetic (it cannot be shadowed by a user-defined name):

```pat
var xs = [1, 2, 3]  # list literal — preferred
var d = {"one": 1}  # dict literal
var s = {1, 2, 3}  # set literal
var ys: list[int] = []  # empty list — the annotation pins the type
```

In expression position, `T[args]` where `T` resolves to a generic type is a
generic instantiation (a type value); `a[i]` on a value is indexing. The
disambiguation is semantic (name resolution), not syntactic.

## Expressions (continued)

```
args          = arg { "," arg } [","] ;
arg           = [IDENT "="] expr ;
primary       = IDENT
              | literal
              | "none" | "true" | "false"
              | "(" [expr] ")"
              | list_display
              | dict_or_set_display
              | move_expr ;
move_expr     = "move" IDENT ;

list_display  = "[" [expr { "," expr } [","]] "]"
              | "[" expr "for" target_list "in" expr ["if" expr] "]" ;
dict_or_set_display
              = "{" [entry { "," entry } [","]] "}"
              | "{" expr { "," expr } [","] "}"
              | "{" expr ":" expr "for" target_list "in" expr ["if" expr] "}" ;
entry         = expr ":" expr ;
                (* "{}" is an empty dict; "{1, 2}" is a set *)
```

Notes:

- `**` is right-associative: `2 ** 3 ** 2` = `2 ** (3 ** 2)`.
- `-2 ** 2` = `-(2 ** 2)`, as in Python.
- `a += b` desugars to `a = a + b` (requires a mutable place).
- `x in c` desugars to the `Contains` trait; `not in` is its negation.
- `a[i]` / `a[i:j]` index and slice; `a[i] = v` is index assignment.
- Keyword arguments: `f(x = 1, y = 2)`, `obj.m(x = 1)`, on functions and methods alike; an omitted parameter takes its default (below).
- Class construction: `Vec2(1.0, 2.0)` or `Vec2(x = 1.0, y = 2.0)`.

### Parameters: defaults and keywords

A parameter may have a default value, `def connect(host: str, port: int
= 443, retries: int = 3)`. A call passes its arguments by position, by
name, or both (positional first): `connect("a")`, `connect("a", 80)`,
`connect("a", retries = 5)`, `connect(port = 80, host = "a")`.

- A default is an expression of its parameter's type, checked like any
  expression. It sees the module's names, not the function's other
  parameters nor the caller's locals.
- Parameters with a default come after those without one.
- A keyword argument is checked against its parameter's type, as a
  positional one is: `connect("a", port = "80")` is a type error, and so
  is a plain value for an `Option` parameter (`f(body = User(...))`
  where `body: Option[User]`; write `Some(User(...))`). A keyword names
  a parameter of the callee and gives it once.
- A default is evaluated **at every call that omits it**. Python
  evaluates a default once, when the function is defined, so a mutable
  default (`acc: list[int] = []`) is shared by every call there; in pat
  each call gets a fresh value.

`*args` and `**kwargs` are not part of the language. Every parameter is
named and typed in the signature, so a call's possible keywords and
their types are always visible. A function taking several values of one
type takes a list (`f([a, b, c])`) or an `Iterable[T]`; options are
named parameters with defaults, or a class built by name
(`Options(verbose = true, depth = 3)`). *Open:* a typed `*xs: T`
(collected into a `list[T]`), if real code needs it.

### Example

```pat
"""Shopping cart demo."""

class Vec2:
    """A 2D vector.

    x: the horizontal component.
    y: the vertical component.
    """
    x: float
    y: float

    @trait(Add)
    operator +(self, other: Vec2) -> Vec2:
        """Add two vectors component-wise.

        other: the vector to add.
        returns: the sum.
        """
        return Vec2(self.x + other.x, self.y + other.y)

def total(prices: list[float]) -> float:
    """Sum a list of prices.

    prices: the prices.
    returns: their sum.
    """
    var sum = 0.0
    for p in prices:
        sum += p
    return sum

def main():
    """Borrow, clone, move."""
    var cart = [19.99, 5.50, 42.00]
    print(total(cart))
    print(total(cart))

    view = cart
    # cart.append(9.99)     # ERROR: cart is borrowed by `view`
    print(total(view))

    var copy = cart.clone()
    copy.append(9.99)

    moved = move cart
    # print(cart)           # ERROR: cart was moved
```

## Open (not in v1)

- `global` / `nonlocal`
- `yield` as an expression (a value sent into the generator: Python's
  `gen.send(v)`), `yield from`, and a method or a nested function that
  yields
- function decorators (class decorators `@copy` / `@clone` are in v1)
- `is` / `is not` identity operators
