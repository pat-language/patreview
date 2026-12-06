import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1919)

IDENTS = ["x", "y", "i", "n", "count", "total", "p", "q", "node", "buf", "_tmp", "a1", "Max", "len"]
FUNCS = ["f", "g", "printf", "step", "push", "max_of"]
TYPES = ["int", "char", "void", "long"]
BINOPS = ["+", "-", "*", "/", "%", "==", "!=", "<", "<=", ">", ">=", "&&", "||", "&", "|", "^", "<<", ">>"]
ASSIGN = ["=", "+=", "-=", "*=", "/=", "%="]
WORDS = ["note", "TODO fix", "x = y; // nested", "{ not a brace }", "\"quoted\"", "a /* b", "*", "end"]
STRINGS = ['"hello"', '""', '"a\\"b"', '"\\\\"', '"%d\\n"', '"{[(/* no comment */"', '"// no comment"', '"\\t\\x"']


class Src:
    """Builds source text token by token, with random whitespace and comments between tokens."""

    def __init__(self, comment_rate):
        self.parts = []
        self.comment_rate = comment_rate

    def tok(self, *toks):
        for t in toks:
            if self.parts:
                self.parts.append(self.sep(self.parts[-1], t))
            self.parts.append(t)
            if rng.random() < self.comment_rate:
                self.comment()

    def sep(self, prev, t):
        if prev.startswith("//"):
            return "\n" + " " * rng.randint(0, 6)
        r = rng.random()
        glue = prev in "()[]{};," or t in "()[]{};,"
        if glue and r < 0.45:
            return ""
        if r < 0.85:
            return " " * rng.randint(1, 3)
        return rng.choice(["\n", "\n  ", "\n\n    ", " \n "])

    def comment(self):
        w = rng.choice(WORDS)
        if rng.random() < 0.5:
            self.parts.append(rng.choice([" ", "", "\n  "]))
            self.parts.append("// " + w)
        else:
            body = w if rng.random() < 0.7 else w + "\n   * " + rng.choice(WORDS)
            self.parts.append(rng.choice([" ", "", "\n"]))
            self.parts.append("/* " + body + " */")

    def text(self):
        return "".join(self.parts) + "\n"


def expr(s, d):
    r = rng.random()
    if d == 0 or r < 0.3:
        c = rng.random()
        if c < 0.55:
            s.tok(rng.choice(IDENTS))
        elif c < 0.85:
            s.tok(str(rng.choice([0, 1, 2, 10, 255, rng.randint(0, 99999)])))
        else:
            s.tok(rng.choice(STRINGS))
        return
    if r < 0.6:
        expr(s, d - 1)
        s.tok(rng.choice(BINOPS))
        expr(s, d - 1)
    elif r < 0.68:
        s.tok(rng.choice(["-", "!", "~", "*", "&", "+", "-"]))
        expr(s, d - 1)
    elif r < 0.75:
        s.tok("(")
        expr(s, d - 1)
        s.tok(")")
    elif r < 0.85:
        s.tok(rng.choice(FUNCS), "(")
        for k in range(rng.randint(0, 3)):
            if k:
                s.tok(",")
            expr(s, d - 1)
        s.tok(")")
    elif r < 0.9:
        s.tok(rng.choice(IDENTS), "[")
        expr(s, d - 1)
        s.tok("]")
    elif r < 0.95:
        s.tok(rng.choice(IDENTS), rng.choice([".", "->"]), rng.choice(IDENTS))
    else:
        expr(s, d - 1)
        s.tok("?")
        expr(s, d - 1)
        s.tok(":")
        expr(s, d - 1)


def block(s, d, n):
    s.tok("{")
    for _ in range(n):
        stmt(s, d)
    s.tok("}")


def stmt(s, d):
    r = rng.random()
    if d <= 0 or r < 0.3:
        c = rng.random()
        if c < 0.4:
            s.tok(rng.choice(IDENTS), rng.choice(ASSIGN))
            expr(s, 2)
        elif c < 0.6:
            s.tok(rng.choice(FUNCS), "(")
            expr(s, 1)
            s.tok(")")
        elif c < 0.7:
            s.tok(rng.choice(IDENTS), rng.choice(["++", "--"]))
        elif c < 0.8:
            s.tok(rng.choice(["++", "--"]), rng.choice(IDENTS))
        elif c < 0.9:
            s.tok("return")
            expr(s, 2)
        else:
            s.tok(rng.choice(TYPES), rng.choice(["*", ""]) or rng.choice(IDENTS), rng.choice(IDENTS), "=")
            expr(s, 1)
        s.tok(";")
    elif r < 0.45:
        s.tok("if", "(")
        expr(s, 2)
        s.tok(")")
        if rng.random() < 0.2:
            stmt(s, 0)
        else:
            block(s, d - 1, rng.randint(0, 3))
        while rng.random() < 0.4:
            s.tok("else")
            if rng.random() < 0.5:
                s.tok("if", "(")
                expr(s, 1)
                s.tok(")")
            block(s, d - 1, rng.randint(0, 3))
    elif r < 0.55:
        s.tok("while", "(")
        expr(s, 2)
        s.tok(")")
        block(s, d - 1, rng.randint(1, 3))
    elif r < 0.65:
        s.tok("for", "(")
        if rng.random() < 0.8:
            s.tok(rng.choice(IDENTS), "=", "0")
        s.tok(";")
        if rng.random() < 0.8:
            expr(s, 1)
        s.tok(";")
        if rng.random() < 0.8:
            s.tok(rng.choice(IDENTS), rng.choice(["++", "--"]))
        s.tok(")")
        block(s, d - 1, rng.randint(0, 3))
    elif r < 0.72:
        s.tok("do")
        block(s, d - 1, rng.randint(1, 2))
        s.tok("while", "(")
        expr(s, 1)
        s.tok(")", ";")
    elif r < 0.78:
        s.tok("struct", rng.choice(IDENTS), "{")
        for _ in range(rng.randint(0, 3)):
            s.tok(rng.choice(TYPES), rng.choice(IDENTS), ";")
        s.tok("}", ";")
    elif r < 0.84:
        s.tok(rng.choice(FUNCS), "(", rng.choice(IDENTS), ",", "function", "(", ")")
        block(s, d - 1, rng.randint(0, 2))
        s.tok(")", ";")
    elif r < 0.9:
        s.tok(rng.choice(IDENTS), "=", "{")
        for k in range(rng.randint(1, 4)):
            if k:
                s.tok(",")
            expr(s, 0)
        s.tok("}", ";")
    else:
        block(s, d - 1, rng.randint(0, 3))


def program(nfuncs, depth, comment_rate):
    s = Src(comment_rate)
    for _ in range(nfuncs):
        s.tok(rng.choice(TYPES), rng.choice(FUNCS + IDENTS), "(")
        for k in range(rng.randint(0, 3)):
            if k:
                s.tok(",")
            s.tok(rng.choice(TYPES), rng.choice(IDENTS))
        s.tok(")")
        block(s, depth, rng.randint(1, 6))
    return s.text()


def inject(text, kind):
    """Inserts one error, between two tokens' worth of text (at a space or newline)."""
    spots = [i for i, c in enumerate(text) if c in " \n"]
    if kind == "comment":  # no later "*/" may close it
        spots = [i for i in spots if "*/" not in text[i:]]
    i = rng.choice(spots[len(spots) // 3:])
    pieces = {"char": rng.choice(["@", "#", "$", "`", "'", "\\"]), "string": ' "never closed',
              "escape": ' "ends with a backslash\\', "comment": " /* never closed", "close": rng.choice([")", "]", "}"])}
    piece = pieces[kind]
    return text[:i] + piece + text[i:] if kind != "escape" else text[:i] + piece + "\n" + text[i:]


def valid(text):
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref.py")],
                       input=text.encode(), capture_output=True)
    return r.returncode


bad_char = (
    "// odd characters are fine in comments: @ # $ ` ' \\\n"
    "s = \"@#$`'\\\\\"; /* @ ' */ t = s;\n"
    "c = 'x';\n"
    "d = @;\n"
)

spacing = (
    "x=-1;y=- -z;w=a- -b;v=!c;u=~d;t=*p;s=&q;r=a*b;q=a&b;o=-(a);m=f(-a,+b);\n"
    "i++;++i;i--;--i;a[i]++;f(x)--;a=b++ + ++c;a=b--- --c;a=b+++c;\n"
    "return -1;return(x);if(-x)y=*q;while(!done)wait();case -3:x=y?-1:+1;\n"
    "p->next->val=q.first.x;arr[i][j]=m[(i)][j];g()(1);(*fp)(2);sizeof(x);\n"
    "x=\"s\"+1;y=12ab;z=0x1F;a<<=2;b>>=3;c=a<=b>=c==d!=e&&f||g;h=a%b/c;\n"
    "int*p=&x;char**argv;long n=-x*-y;a=-\"str\";b=(-1)-(-2);\n"
)

layout = (
    "\n   \n// only comments first\n  /* b */ /* c */\n/* multi\nline */ // after\n\n"
    "struct s{int a;};f(function(){g();},1);h({1,2},{});a={};\n"
    "if(x){}else{}if(y){a;}else if(z){b;}else{c;}\n"
    "do{i++;}while(i<3);for(;;){}for(i=0;i<n;i++)x++;\n"
    "{{{deep;}}}  { } \n"
    "if(a){b;} // why\nelse{c;}\n"
    "if(a){b;} /* inline */ else {c;}\n"
    "f(a, // first\n  b /* second */, c\n /* own */ , d);\n"
    "x = 1; /* trailing block */ y = 2; z = 3;\n"
    "w = (a\n+\nb)\n;\n"
    "q = 1 /* spans\n  two lines */ + 2; r = 3;\n"
    "/* own line\n   block */ s = 4;\n"
    "t = g(\"}\", '{' == 0);\n".replace("'{'", "x")
)

unclosed = (
    "int main() {\n"
    "    if (a) { b(\"([{\"); /* ) ] } */ }\n"
    "    while (c) {\n"
    "        d[e(f)] = 1; // }\n"
    "        g(h, [k\n"
)

mismatch = (
    "void f() {\n"
    "    x = \"( ] }\" ; /* ( [ { */ // ) ] }\n"
    "    a[b(c]) = 2;\n"
    "    s = \"unterminated\n"
    "}\n"
)

tests = [
    "",
    bad_char,
    spacing,
    layout,
    unclosed,
    mismatch,
    program(4, 3, 0.05),
    program(300, 4, 0.03),
    inject(program(40, 3, 0.03), "escape"),
    inject(program(40, 3, 0.0), "comment"),
]
for t in tests[6:8]:
    assert valid(t) == 0
emit(__file__, tests)
