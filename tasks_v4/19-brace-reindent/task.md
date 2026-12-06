# 19 — Brace-language re-indenter

Tokenize a source file written in a C-like language with braces and print it again in a
canonical layout: one statement per line, four spaces of indentation per open brace, and
fixed spacing between tokens. A malformed file gets a single error line instead.

## Input

The whole of standard input is the source text. It contains only printable ASCII
characters (space to `~`) and newlines `\n`. Lines and columns are numbered from 1; a
column counts characters within its line.

## Tokens

The text is read from left to right. Spaces and newlines separate tokens and are otherwise
skipped. At each other position, the first rule that applies gives the next token:

1. `//` starts a **line comment**, which extends up to (not including) the next newline or
   the end of the input.
2. `/*` starts a **block comment**, which extends up to and including the first `*/` after
   that `/*` (`/*/` does not close it). It may span several lines. No `*/` →
   `unterminated comment`.
3. `"` starts a **string**, which extends up to and including the next `"` not taken by an
   escape. A backslash and the character following it form an escape (so `\"` and `\\` do
   not end the string); the string ends with `"`. Reaching a newline or the end of the input
   before the closing `"` (an escape included: a backslash may not be followed by a
   newline) → `unterminated string`.
4. A letter (`A-Z`, `a-z`) or `_` starts a **word**: the longest run of letters, digits and
   `_`. The words `if else while for do return switch case` are **keywords**; the others
   are **identifiers**.
5. A digit starts an **integer**: the longest run of digits (`12ab` is the integer `12`, then
   the identifier `ab`).
6. Otherwise the longest of these **operators** that matches is taken:
   `== != <= >= && || ++ -- += -= *= /= %= << >> ->` and
   `+ - * / % = < > ! & | ^ ~ ? : . ( ) { } [ ] ; ,`.
7. Otherwise → `unexpected character 'c'` (c is that character).

Comments are tokens too. Every token keeps its exact source text.

**Brackets.** While reading, the brackets `( [ {` are matched with `) ] }` (those inside
comments and strings do not count). A closing bracket that does not match the innermost
unclosed opening bracket, or that comes when none is open → `unexpected 'X'` (X is the
closing bracket). If brackets are still unclosed at the end of the input →
`unclosed 'X'`, where X is the innermost unclosed opening bracket.

## Errors

The first error met while reading from left to right is reported as
`error at L:C: MESSAGE`, where L:C is the position of: the opening `/*` (unterminated
comment), the opening `"` (unterminated string), the character (unexpected character), the
closing bracket (unexpected bracket), or the innermost unclosed opening bracket (unclosed
bracket, found only after the whole input is read). Nothing else is printed; exit code 1.

## Layout

Without error, the tokens are printed in their order, distributed on output lines. Each
output line is `4 * D` spaces followed by its tokens, where D is the **depth** when the
line's first token is placed. Within a line, consecutive tokens are separated by one space
or by nothing (spacing rules below). There are no empty lines. Exit code 0; an input
without tokens prints nothing.

The depth starts at 0. The tokens are processed in order with a flag **break**, initially
set; "start a new line" means that the token becomes the first token of a new output line,
"append" means that it goes at the end of the current line.

**Comment token.**
- If no newline separates it from the previous token in the source (spaces only, or the
  previous token ends on the line where the comment starts), append it, whatever the flag.
  Such a comment is **trailing**. Otherwise (or if it is the first token) start a new line.
- Then, if it is a line comment or a non-trailing block comment, set break. A trailing block
  comment leaves break unchanged.

**Other token T.**
- If T is `}`, first decrease the depth by 1.
- If T is `}`, or break is set, or T is the first token, start a new line; otherwise append.
  Then clear break.
- Then:
  - after `{`: increase the depth by 1 and set break;
  - after `;`: set break, unless the innermost unclosed bracket (after this `;`) is `(` or
    `[` (as in `for (i = 0; i < n; i++)`);
  - after `}`: set break, unless the next token is `else`, `;`, `,` or `)` (comments count as
    tokens here).

A block comment is printed with its exact text, newlines included; whatever follows on the
same output line comes after its `*/`.

## Spacing

Some tokens are classified from the **previous code token** (the closest earlier token that
is not a comment). A code token is an **operand end** if it is an identifier, an integer, a
string, `)`, `]`, or a postfix `++`/`--`.

- `++` and `--` are **postfix** if the previous code token exists and is an operand end;
  otherwise they are **prefix**.
- `+ - * &` are **unary** if there is no previous code token or it is not an operand end;
  otherwise they are binary. `!` and `~` are always unary, and prefix `++ --` count as
  unary.

Between a token P and the next token T on the same output line there is one space, except
that there is nothing when one of these holds, and neither P nor T is a comment:

1. T is `;` `,` `)` `]` `.` `->` or a postfix `++`/`--`;
2. P is `(` `[` `.` `->` or a unary operator;
3. T is `(` or `[`, and P is an identifier, `)` or `]`.

So `f(-1)`, `a[i]++`, `return -x`, `x = y - -z`, `if (a)`, `while (!done)`, but also
`char * *p` (the first `*` follows an identifier, hence binary). There is always one space
before and after a comment on the same line.

Every output line ends with `\n`.

## Examples

### Example 1

Input:
```
// compute things
int main(int argc,char**argv){int i=0;for(i=0;i<argc;i++){if(argv[i][0]==120)return -1;}
  while (i-->0) { total += -i * 2; p->next = q.first; }   // count down
  if(a&&!b){x=y?1:2;}else if(c){f(-1, - 2);}else{ /* nothing */ }
    // own line
  printf("%d \"quoted\"\n",x);
  struct s{int a;int b;}; do{ ++i; } while(i<10);
  /* a block comment
     on two lines */ x = "a\\";   y  =  a[ i ]/*inline*/+1 ;
  for(;;){g ( x , y ) ;} call(function(){ step(); },  0);
  return(0);}
```

Output:
```
// compute things
int main(int argc, char * *argv) {
    int i = 0;
    for (i = 0; i < argc; i++) {
        if (argv[i][0] == 120) return -1;
    }
    while (i-- > 0) {
        total += -i * 2;
        p->next = q.first;
    } // count down
    if (a && !b) {
        x = y ? 1 : 2;
    } else if (c) {
        f(-1, -2);
    } else { /* nothing */
    }
    // own line
    printf("%d \"quoted\"\n", x);
    struct s {
        int a;
        int b;
    };
    do {
        ++i;
    }
    while (i < 10);
    /* a block comment
     on two lines */
    x = "a\\";
    y = a[i] /*inline*/ + 1;
    for (;;) {
        g(x, y);
    }
    call(function() {
        step();
    }, 0);
    return (0);
}
```

Exit code: 0

### Example 2

Input:
```
void f() {
    s = "never closed;
    g(x[1)];
}
```

Output:
```
error at 2:9: unterminated string
```

Exit code: 1
