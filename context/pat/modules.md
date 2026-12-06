# pat modules

A **module** is a `.pat` file. A program is the entry file given to
`pat run` / `patc` and, transitively, the files it imports.

## Imports

```pat
import modules.geometry as geo        # a module alias
from modules.shapes.circle import Circle, area as circle_area
```

- `import a.b [as m]` loads `<root>/a/b.pat`, where `<root>` is the
  importing module's **package directory**: the entry file's directory
  for the program's own modules, the dependency's directory for a
  dependency's modules (spec/tooling.md, Projects). A dependency's
  modules import each other by their bare names (`import index`) and
  reach their own files, whatever modules the program defines. The alias
  is `m`, or the last component (`b`).
- A file is one module, whatever path imports it: a dependency's `index`
  imported as `mylib.index` by the program and as `index` by its
  sibling is one module, loaded and initialized once, its names the
  same through either path.
- `from a.b import x [as y], z` binds the names directly.
- `std.*` is the builtin standard library, never a file; its modules
  import in the same forms (`import std.math`, then `math.sqrt`;
  `from std.fs import exists as file_exists`).
- A module loads once. Modules initialize in dependency order: an
  imported module's top-level statements run before the importer's, each
  exactly once; the entry's run last, then its `main`. Only the entry's
  `main` runs: a `main` in an imported module is a plain function of that
  module (`m.main()` calls it).
- An import cycle is a compile error (`import cycle: a.pat -> b.pat ->
  a.pat`); a missing file, or a name the module does not define, is a
  compile error at the import.

## Namespaces

Each module has its own module-level names — functions, classes, enums
(and their variants), traits, top-level bindings, extern functions. Two
modules may define the same name; each module's uses reach its own
definition, and an importer reaches either through the module:

```pat
import geo.flat as flat
import geo.polar
from geo.polar import Vec2 as Polar

var a: flat.Vec2 = flat.Vec2(3.0, 4.0)   # a type through its module
var p: Polar = polar.Vec2(2.0, 0.5)
match polar.quadrant(p):
    case polar.East: ...                  # a variant through its module
    case polar.Other(t): ...
```

- `m.x` names the `x` of the module bound to `m`, in an expression, in a
  type (`m.Vec2`, `list[m.Vec2]`) and in a pattern (`m.Some`,
  `m.Big(n)`). `m.x` where `m` does not define `x` is an error. A
  module-level binding declared `private` (spec/ownership.md#5b) is
  defined for its own module only: `from m import x` and `m.x` on it are
  errors ("name `x` of module `m` is private").
- `from m import x [as y]` binds `y` (or `x`) to `m`'s `x`. Importing a
  name the module itself defines is an error (import it under another
  name).
- Within a module, its own names are reached unqualified.
- Inside a function, a local of the same name shadows a module-level
  name from where it is bound to the end of its block; assigning to a
  module-level `var` assigns that variable.

Linking: the checker, the interpreter and the backends see one linked
program. A name defined in one module links under itself, so a program
whose names are all distinct links exactly as written. A name defined in
more than one module links, in each imported module, under its
qualified name (`geo.flat.Vec2`); the entry file's keeps its name. An
imported module's extern functions always link qualified, so a builtin
of the same name (std.fs's `open`) stays the importer's; they keep their
C symbol. A module's own definition named like a builtin or a std name
(`read_file`) links qualified too, the entry file's included: it is that
module's, and every other module's `read_file` stays std.fs's.
Diagnostics name a type by its linked name (`expected geo.polar.Vec2,
found geo.flat.Vec2`). A value shows the name as declared: `print`
writes `Vec2(r = 2.0, t = 0.5)` and `East`, whatever the module, so a
program's output does not depend on the other modules it imports.

The language server resolves each use to its own module's definition;
renaming a name that more than one module defines is refused (the
rename is by text, and would reach every module's definition).

## Files

Every file has a module docstring (the lint). `patfmt` formats files one
by one. A module-level `var` is a global of the program; an importer sees
it through its alias (`geo.origin`).
