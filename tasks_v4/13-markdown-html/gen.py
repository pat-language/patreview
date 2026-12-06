import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1313)
WORDS = ["alpha", "beta", "x", "y2", "a&b", "<p>", '"q"', "it's", "1.5", "#", "-", ">", "~", "_u_", "c:\\d"]
TOKENS = ["*", "*", "**", "**", "***", "`", "[", "]", "(", ")", "\\*", "\\\\", "\\`", "\\[", "\\q", "\\"]


def inline_text(n):
    out = []
    for _ in range(n):
        r = rng.random()
        if r < 0.45:
            out.append(rng.choice(WORDS))
        elif r < 0.75:
            out.append(rng.choice(TOKENS))
        elif r < 0.82:
            out.append("`" + rng.choice(WORDS + ["*a*", "\\", "[x](y)"]) + "`")
        elif r < 0.9:
            out.append("[" + inline_text(rng.randint(0, 3)) + "](" + rng.choice(["u", "http://h/?a=1&b=<2>", "a b", "", "x\\y", "*s*"]) + ")")
        elif r < 0.95:
            w = rng.choice(WORDS)
            d = rng.choice(["*", "**", "***"])
            out.append(d + w + d)
        else:
            out.append(rng.choice(WORDS) + rng.choice(["*", "**"]) + rng.choice(WORDS))
        if rng.random() < 0.7:
            out.append(" " * rng.choice([1, 1, 1, 2]))
    return "".join(out)


def text_line():
    while True:
        s = " " * rng.choice([0, 0, 0, 1, 3]) + inline_text(rng.randint(1, 8))
        if s.strip(" ") and kind(s) == "text":
            return s


def kind(line):
    import re
    if line.strip(" ") == "":
        return "blank"
    if line.startswith("~~~") or line.startswith(">"):
        return "other"
    if re.fullmatch(r"(#{1,6}) (.*)", line) or re.fullmatch(r"-{3,}", line):
        return "other"
    if re.fullmatch(r"( *)(-|[0-9]{1,9}\.) (.*)", line):
        return "other"
    return "text"


def list_lines(n):
    out = []
    level = 0
    for _ in range(n):
        level = max(0, min(level + rng.choice([-2, -1, 0, 0, 0, 1, 1, 2]), 4))
        indent = 2 * level + (1 if rng.random() < 0.1 else 0)
        marker = rng.choice(["-", "-", "1.", "2.", "7.", "01.", "0.", "10."]) if rng.random() < 0.9 else "-"
        out.append(" " * indent + marker + " " + inline_text(rng.randint(0, 5)))
    return out


def block(depth):
    r = rng.random()
    if r < 0.3:
        return [text_line() for _ in range(rng.randint(1, 4))]
    if r < 0.42:
        return ["#" * rng.randint(1, 7) + " " + inline_text(rng.randint(0, 5))]
    if r < 0.47:
        return ["-" * rng.randint(3, 6)]
    if r < 0.67:
        return list_lines(rng.randint(1, 8))
    if r < 0.77:
        code = [rng.choice(["", "  x = a < b && c", "*not em*", "> not quote", "# no", "- no", "~~", "```"])
                for _ in range(rng.randint(0, 4))]
        tail = ["~~~"] if rng.random() < 0.9 else []
        return ["~~~" + rng.choice(["", "", "py", " rust ", "a<b"])] + code + tail
    if r < 0.9 and depth < 3:
        inner = document(rng.randint(1, 3), depth + 1)
        return [rng.choice([">", "> "]) + l if l or rng.random() < 0.5 else ">" for l in inner]
    return [text_line()]


def document(nblocks, depth=0):
    lines = []
    for _ in range(nblocks):
        if lines and rng.random() < 0.6:
            lines.append(rng.choice(["", "", "   "]))
        lines += block(depth)
    return lines


def doc_input(lines):
    return "".join(l + "\n" for l in lines)


INLINE = [
    "*a* **b** ***c*** ****d****", "*a **b** c*", "**a *b* c**", "**a *b***", "***a* b**", "*a**b*", "**a*", "*a**",
    "2 * 3 * 4 = 24", "* a *", "** **", "*", "**", "***", "a*b*c", "*a\nb*", "`code *x*` *y*", "`a` `b", "``",
    "\\*a\\* \\\\*b*", "\\q \\", "back\\`tick` x`", "a & b < c > d \"e\"", "[t](u) [t](a b) [t]() [t] (u)",
    "[a [b](c) d](e)", "[*x*](u) *[y](v)*", "*[a*](b)", "[a](b)c)", "[a](b(c)", "[`]`](u)", "\\[a](b) [a\\](b)",
    "[[a]](b)", "**[a](u)**x**", "*`*`*", "[a](*u*)",
]

LISTS = [
    "- a\n- b\n- c", "1. a\n2. b", "3. a\n1. b", "0. zero", "007. x", "1234567890. not an item", "-x\n- y",
    "- \n-  \n- end", "- a\n  - b\n    - c\n  - d\n- e", "  - starts deep\n    - deeper", "- a\n      - jump",
    "- a\n   - odd\n     - odder", "- a\n1. b\n- c", "- a\n  - b\n  1. c\n  - d", "1. a\n  - b\n2. c\n  3. d",
    "- a\ntext after\n- b", "- a\n\n- b", "- a\n  - b\n# h\n- c", "- *a\n- b*", "- - x", "-- x", "  1. a\n 2. b",
    "- a\n    - b\n  - c\n      - d\n- e\n  - f",
]

BLOCKS = [
    "# h1\n## h2\n###### h6\n####### h7\n#\n# \n#x\n  # sp\n#   spaced   ", "---\n----\n--\n- --\n---x\n ---",
    "para\n---\npara", "> q\n>q\n>\n>  two", "> # h\n> - a\n>   - b\n> > deep\n> > > deeper",
    "> a\nlazy\n> b", "~~~\n> x\n# y\n~~~", "~~~js\ncode\n~~~ \nstill code\n~~~", "> ~~~\n> code\nnot code",
    "~~~ a b \n~~~", "~~~\n", "  ~~~\nnot fence", "~~~~\nx\n~~~", "line1  \n   line2\nline3", "   \n  \n",
    "> \n>\n", "&<>\"'", ">>x\n> >y",
]


def joined(cases):
    return doc_input("\n\n".join(cases).split("\n"))


tests = [
    "",
    joined(INLINE),
    joined(LISTS),
    joined(BLOCKS),
    doc_input(document(15)),
    doc_input(document(25)),
    doc_input(document(40)),
    doc_input(document(60)),
    doc_input([text_line() for _ in range(60)] + [""] + list_lines(80)),
    doc_input(document(1500)),
]
emit(__file__, tests)
