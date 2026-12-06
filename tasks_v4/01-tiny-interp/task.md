# 01 — Tiny interpreter

Check and run a program written in a tiny line-based language with integer variables,
loops and functions. A program with a static error is rejected before it runs; a runtime
error stops the program.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
Lines are numbered from 1. On each line, everything from the first `#` to the end of the
line is a comment and is removed. A line with nothing left but spaces is ignored; every
other line holds exactly one statement.

## Tokens

A line is read from left to right as a sequence of tokens; spaces separate tokens and are
otherwise ignored.

- A **word** is a maximal run of letters (`A-Z`, `a-z`), digits and `_`. A word made only of
  digits is an **integer**; a word starting with a digit and containing anything else
  (`12ab`) is a syntax error. Other words are **keywords** (`let print if else end while
  func return and or not`) or **names** (case-sensitive).
- **Operators**: `== != <= >= < > = + - * / % ( ) ,`. At each position the longest operator
  that matches is taken (`<=` is one token, `=<` is `=` then `<`).
- Any other character (a tab included) is a syntax error.

## Statements

`NAME` is a name, `EXPR` an expression (below).

| statement | meaning |
|---|---|
| `let NAME = EXPR` | create or overwrite variable NAME in the current scope |
| `NAME = EXPR` | assign to an existing variable NAME of the current scope |
| `NAME(EXPR, ...)` | call a function and discard its result (zero or more arguments) |
| `print EXPR, EXPR, ...` | print one or more values on one line, separated by one space |
| `if EXPR` | start an `if` block |
| `else` | separate the `if` block's two branches |
| `end` | close the innermost open block |
| `while EXPR` | start a `while` block |
| `func NAME(NAME, ...)` | start a function definition with zero or more parameters |
| `return EXPR` | return a value from the current function |

A line that does not match one of these forms exactly, with every token used, is a syntax
error.

## Expressions

From the loosest to the tightest binding:

| level | operators | |
|---|---|---|
| 1 | `or` | left-associative |
| 2 | `and` | left-associative |
| 3 | `not` | prefix, may repeat: `not not x` |
| 4 | `== != < <= > >=` | at most one per level: `a < b < c` is a syntax error |
| 5 | `+ -` | left-associative |
| 6 | `* / %` | left-associative |
| 7 | `-` | prefix (unary minus), may repeat |

An operand at the tightest level is an integer, a name (a variable), a call `NAME(EXPR,
...)` with zero or more arguments, or `( EXPR )`. In grammar form:

```
expr    = and { "or" and }
and     = not { "and" not }
not     = "not" not | compare
compare = sum [ ( "==" | "!=" | "<" | "<=" | ">" | ">=" ) sum ]
sum     = product { ( "+" | "-" ) product }
product = unary { ( "*" | "/" | "%" ) unary }
unary   = "-" unary | INTEGER | NAME | NAME "(" [ expr { "," expr } ] ")" | "(" expr ")"
```

So `not a == b` is `not (a == b)`, and `1 + not 0` is a syntax error.

## Static errors

Before anything runs, the lines are checked from first to last. The first error found is
reported, and nothing else is printed (exit code 2). For each non-ignored line, in order:

1. the line is not a valid statement → `line N: syntax error`;
2. `func` while a block (`if`, `while` or `func`) is open → `line N: nested func`;
   `func` with the name of a function defined on an earlier line → `line N: duplicate func
   NAME`; `func` with a parameter name that appears earlier in its own list →
   `line N: duplicate parameter NAME` (these three checks in this order);
3. `return` while no `func` block is open → `line N: return outside func`;
4. `else` when the innermost open block is not an `if` block, or is an `if` block that
   already had its `else` → `line N: unexpected else`;
5. `end` with no open block → `line N: unexpected end`.

If all lines pass and a block is still open after the last line, the error is
`line N: missing end`, where N is the line that opened the innermost unclosed block.

## Running

Functions may be called from anywhere, including from lines before their definition.
Function names and variable names are separate: `f(1)` always calls function `f`, `f`
alone always reads variable `f`. The top-level statements (those outside every `func`
block) run in order; a function body runs only when the function is called.

**Scopes.** The top-level statements share one scope, initially empty. Each call gets a new
scope that holds only its parameters, bound to the argument values. Code in a function sees
only its own call's scope: neither the top-level variables nor those of its caller. `if`
and `while` blocks do not create scopes.

**Statements.**
- `let NAME = EXPR`: evaluate EXPR, then set NAME in the current scope.
- `NAME = EXPR`: evaluate EXPR, then, if NAME does not exist in the current scope, the error
  is `undefined variable NAME`; otherwise set it.
- `print`: evaluate the expressions from left to right, then print the values (in decimal) on one line.
  If an expression fails, the statement prints nothing (output printed by functions called
  while evaluating them stays printed).
- `if`: if the condition's value is not 0 run the first branch, otherwise the `else` branch
  if there is one. `while`: evaluate the condition; while it is not 0, run the body and
  evaluate it again.
- `return EXPR` ends the current call with that value; a call whose body ends without a
  `return` returns 0.

**Expressions.** Values are integers. Binary operators evaluate their left operand, then
their right operand, then apply the operation, except `and` and `or`:
- `+ - *` as usual; unary minus negates.
- `/` is integer division truncating toward zero (`-7 / 2` is -3); `%` is the remainder
  `a - b * (a / b)`, which has the sign of `a` (`-7 % 2` is -1, `7 % -2` is 1). Either with a
  right operand 0 → `division by zero`.
- Comparisons give 1 if true, 0 if false. `not x` gives 1 if x is 0, else 0.
- `a and b`: evaluate `a`; if it is 0 the result is 0 and `b` is not evaluated, otherwise the
  result is 1 if `b` is not 0, else 0. `a or b`: evaluate `a`; if it is not 0 the result is 1
  and `b` is not evaluated, otherwise the result is 1 if `b` is not 0, else 0.
- Reading a variable that does not exist in the current scope → `undefined variable NAME`.
- A call `NAME(args)` is checked and run in this order:
  1. no function NAME is defined → `undefined function NAME`;
  2. the number of arguments differs from the number of parameters →
     `wrong number of arguments for NAME`;
  3. the arguments are evaluated from left to right;
  4. if 50 calls are already active (started and not yet returned) → `stack overflow`;
  5. the body runs in a new scope.

**Runtime errors.** The first runtime error stops the program: after everything printed so
far, it prints `line N: MESSAGE`, where N is the line of the statement being run when the
error happens (inside a function body, the line in the body; a failing call is reported at
the line of the statement containing the call). Exit code 1. A program that ends without
error exits with code 0.

In the tests, every integer token has at most 18 digits and every value computed
(intermediate ones included) fits in a signed 64-bit integer.

Every output line ends with `\n`.

## Examples

### Example 1

Input:
```
# functions see only their parameters and their own variables
func gcd(a, b)
    while b != 0
        let t = a % b
        a = b
        b = t
    end
    return a
end
func collatz(n)
    let steps = 0
    while n != 1
        if n % 2 == 0
            n = n / 2
        else
            n = 3 * n + 1
        end
        steps = steps + 1
    end
    return steps
end
func noisy(x)
    print x
end
let n = 27
print gcd(84, -36), collatz(n), n
print -7 / 2, -7 % 2, 7 % -2, -(2 - 5) * 4
print not 1 == 2, 3 > 2 and 2 > 3, 0 or -4, 0 and undefined_var
print noisy(5) + 1
let i = 0
while i < 3 and down(i) > 0
    i = i + 1
end
print i
func down(k)
    return 2 - k
end
func bump(x)
    total = total + x   # no global is visible here
    return total
end
let total = 10
print bump(5)
```

Output:
```
12 111 27
-3 -1 1 12
1 0 1 0
5
1
2
line 39: undefined variable total
```

Exit code: 1

### Example 2

Input:
```
print 1
func twice(x)
    return 2 * x
end
func twice(y)
    return y + y
end
print twice(3
if 1
```

Output:
```
line 5: duplicate func twice
```

Exit code: 2
