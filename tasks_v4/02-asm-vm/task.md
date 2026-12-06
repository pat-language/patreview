# 02 — Assembler and stack machine

Assemble a small stack-machine program in two passes, then run it. If the program has
assembly errors, report all of them and do not run it.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
Lines are numbered from 1. On each line, everything from the first `;` to the end of the line
is a comment and is removed. What remains is split into **tokens** separated by one or more
spaces (leading and trailing spaces allowed). A line with no token is ignored.

A line holds, in order: zero or more **label definitions**, then optionally one
**instruction** (a mnemonic followed by its operand tokens).

- A **label definition** is a token ending with `:`; every token at the start of the line
  that ends with `:` is a label definition (so `a: b: push 1` defines `a` and `b`). Its
  **name** is the token without the final `:`.
- A **name** is a letter or `_` followed by zero or more letters, digits or `_`
  (case-sensitive).
- An **integer** is an optional `-` followed by 1 to 18 decimal digits (`7`, `-12`, `007`).
- A **register** is `r0`, `r1`, ..., `r7` (exactly these eight tokens).

A label refers to the first instruction that is on its own line or on a later line. If
there is no such instruction, it refers to the end of the program (jumping there stops the
program, as falling off the end does).

## Instructions

Mnemonics are lowercase and case-sensitive. The machine has a data stack of integers
(initially empty), a call stack of return addresses (initially empty), eight registers
`r0`..`r7` and 256 memory cells at addresses 0 to 255 (all initially 0).

"Pop `b`, pop `a`" means: remove the top value (`b`), then the new top value (`a`).

| instruction | needs | effect |
|---|---|---|
| `push N` | 0 | push integer N |
| `pop` | 1 | remove the top value |
| `dup` | 1 | push a copy of the top value |
| `swap` | 2 | exchange the top two values |
| `over` | 2 | push a copy of the second value from the top |
| `add` `sub` `mul` | 2 | pop `b`, pop `a`, push `a + b`, `a - b`, `a * b` |
| `div` `mod` | 2 | pop `b`, pop `a`, push `a / b` (truncated toward zero: `-7 / 2` is -3) or the remainder `a - b * (a / b)` (sign of `a`: `-7 mod 2` is -1) |
| `eq` `lt` | 2 | pop `b`, pop `a`, push 1 if `a == b` (`eq`) or `a < b` (`lt`), else 0 |
| `load R` | 0 | push the value of register R |
| `store R` | 1 | pop a value into register R |
| `peek` | 1 | pop address `a`, push the memory cell `a` |
| `poke` | 2 | pop address `a`, pop value `v`, store `v` in memory cell `a` |
| `jmp L` | 0 | continue at label L |
| `jz L` | 1 | pop a value; continue at L if it is 0 |
| `jnz L` | 1 | pop a value; continue at L if it is not 0 |
| `call L` | 0 | push the address of the next instruction on the call stack, continue at L |
| `ret` | 0 | pop an address from the call stack and continue there |
| `print` | 1 | pop a value and print it on its own line, in decimal |
| `halt` | 0 | stop the program |

`push` takes an integer, `load` and `store` a register, `jmp` `jz` `jnz` `call` a label name;
every other instruction takes no operand. "needs" is the number of values the data stack
must hold for the instruction to run.

## Assembly errors

Every line is checked; all errors are reported. On a line, each label definition is checked
from left to right, then the instruction:

- a label definition whose name is not a valid name → `bad label T` (T is the whole token,
  `:` included);
- a valid name already defined on an earlier line or earlier on the same line → `duplicate
  label NAME` (the first definition stays in force; a valid name counts as defined even when
  the rest of its line has errors).

For the instruction, the first failing check in this order gives its only error:

1. the mnemonic is not one of the instructions above → `unknown instruction M`;
2. too few operand tokens → `missing operand`; too many → `too many operands`;
3. the operand is not an integer (`push`), a register (`load`/`store`) or a name (label
   operand) → `bad number T`, `bad register T`, `bad label T` (T is the operand token);
4. a label operand that is not defined anywhere in the program → `undefined label NAME`.

If there is at least one error, the output is one line `line N: MESSAGE` per error, sorted
by line number, and on the same line in the order the checks above produce them (label
definitions from left to right, then the instruction). Nothing is run, exit code 2.

## Execution

Execution starts at the first instruction and proceeds in order, jumps aside. Running past
the last instruction stops the program, like `halt`. A **step** is one executed
instruction (`halt` included).

Before running an instruction, these checks are made in order; the first that fails stops
the program with a runtime error, and the instruction has no effect:

1. 100000 steps have already been executed → `step limit exceeded`;
2. the data stack holds fewer values than the instruction needs → `stack underflow`;
3. `div` or `mod` with `b = 0` → `division by zero`;
   `peek` or `poke` with an address outside 0..255 → `bad address A` (A in decimal);
   `call` when the call stack already holds 256 addresses → `call stack overflow`;
   `ret` with an empty call stack → `call stack empty`.

A runtime error prints `runtime error at line N: MESSAGE`, where N is the line of the
instruction being run, after everything printed so far; exit code 1.

When the program stops normally (`halt` or running past the end), the last output line is
`halted after K steps`; exit code 0. A program with no instruction prints
`halted after 0 steps`.

Every value, intermediate ones included, fits in a signed 64-bit integer in the tests.
Every output line ends with `\n`.

## Examples

### Example 1

Input:
```
; factorials of 1..5, kept in memory, printed in reverse
        push 1
        store r1          ; r1 = n
loop:   load r1
        call fact
        load r1
        poke              ; mem[n] = n!
        load r1
        push 1
        add
        dup
        store r1
        push 6
        lt
        jnz loop
        push 5
back:   dup
        peek
        print
        push 1
        sub
        dup
        jnz back
        pop
        push -7
        push 2
        mod
        print
        halt
; fact: replaces n on top of the stack with n!
fact:   push 1
        swap
f_loop: dup
        jz f_end
        dup
        store r2
        mul
        load r2
        push 1
        sub
        jmp f_loop
f_end:  pop
        ret
```

Output:
```
120
24
6
2
1
-1
halted after 269 steps
```

Exit code: 0

### Example 2

Input:
```
start:  push 10
        push
        push 1 2
        push x1
        Push 3
        add 4     ; extra operand
start:  jmp nowhere
2go:    jz start
end: start2: load r8
        store r7 ; fine
        call 9lives
        call end
```

Output:
```
line 2: missing operand
line 3: too many operands
line 4: bad number x1
line 5: unknown instruction Push
line 6: too many operands
line 7: duplicate label start
line 7: undefined label nowhere
line 8: bad label 2go:
line 9: bad register r8
line 11: bad label 9lives
```

Exit code: 2
