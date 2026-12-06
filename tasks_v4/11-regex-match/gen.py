import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1111)
ATOMS = ["a", "b", "c", "x", " ", ".", "\\.", "\\*", "\\\\", "\\-", "]", "-", "/", "{", "1",
         "[ab]", "[a-c]", "[^a]", "[^ ]", "[0-9]", "[\\]x]", "[.*]", "[a-a]", "[\\-a-b]", "[[]"]
ERRORS = ["", "a\\", "\\q", "\\d", "*a", "a**", "a+?", "(*a)", "a|*", "^*", "$+", "a)", "())", "(a",
          "((a)|b", "(a(b)c", "[", "[a", "[]", "[^]", "[a-", "[a-]", "[-a]", "[a--b]", "[a-b-c]",
          "[z-a]", "[b-a-]", "[\\", "[a\\q]", "[\\]-\\[]", "a(b|[c)", "[a](", "a|b)c(", "x\\"]
SUBJ = "abcx .*\\-]/{1"

# The reference's parser and matcher, to steer the generator away from patterns that
# match the empty string (they make every subject print "0 0 []").
_ref = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref.py")) as _f:
    exec(_f.read().replace("\nmain()\n", "\n"), _ref)


def nullable(p):
    try:
        return _ref["NFA"](_ref["Parser"](p).parse()).search("x") == (0, 0)
    except _ref["PatternError"]:
        return False


def rpat(d):
    r = rng.random()
    if d == 0 or r < 0.3:
        return rng.choice(ATOMS)
    if r < 0.5:
        return rpat(d - 1) + rpat(d - 1)
    if r < 0.62:
        return "(" + rpat(d - 1) + "|" + rpat(d - 1) + ")"
    if r < 0.72:
        return "(" + rpat(d - 1) + ")" + rng.choice("*+?")
    if r < 0.82:
        return rng.choice(ATOMS) + rng.choice("*+?")
    if r < 0.88:
        return rng.choice(["^", "$"]) + rpat(d - 1) if rng.random() < 0.5 else rpat(d - 1) + "$"
    if r < 0.94:
        return rpat(d - 1) + "|" + rpat(d - 1)
    return "(" + rng.choice(["", "|", "a|", "|b"]) + rpat(d - 1) + ")"


def pattern(d, bad_rate):
    while True:
        p = rpat(d)
        if rng.random() < bad_rate:
            k = rng.randint(0, len(p))
            p = p[:k] + rng.choice(["(", ")", "[", "]", "*", "\\", "-", "|", "?", "\\z"]) + p[k:]
        if len(p) <= 60 and (not nullable(p) or rng.random() < 0.15):
            return p


def subject(maxlen, alphabet=SUBJ):
    while True:
        s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, maxlen)))
        if not s.startswith("/"):
            return s


def block(p, subjects):
    return "/" + p + "/\n" + "".join(s + "\n" for s in subjects)


def blocks(k, d, bad_rate, nsub, maxlen):
    return "".join(block(pattern(d, bad_rate), [subject(maxlen) for _ in range(nsub)]) for _ in range(k))


POSIX = [
    ("(a|ab)(c|bcd)", ["abcd", "abc", "xabcd"]),
    ("a|ab|abc", ["abcd", "xab"]),
    ("(a|ab)(bc|c)?", ["abc", "ab"]),
    ("x*", ["yxx", "xxy", ""]),
    ("(a*)(ab)*b", ["aabab", "ab", "b"]),
    ("(ab|a)(bc|c)*", ["abcbc", "abcc"]),
    ("b|ab*", ["abbb", "cbbb"]),
    ("(a|b)*c|ab", ["ababd", "ababc"]),
    ("c?|abc", ["abc", "zabc"]),
    ("(|a)(|b)(|c)", ["abc", "bc", "cab"]),
    ("a+?b", ["aaab", "b", "ab"]),
    ("((a))", ["xa"]),
]

ANCHORS = [
    ("", ["", "abc"]),
    ("^", ["abc"]),
    ("$", ["abc", ""]),
    ("^$", ["", " "]),
    ("a$", ["aaa", "aab"]),
    ("^a", ["aaa", "baa"]),
    ("a^b", ["ab", "a^b"]),
    ("a\\^b", ["xa^b"]),
    ("(^a|b)+", ["abab", "bab"]),
    ("(a|$)(b|^)", ["xa", "ab", "b"]),
    ("x|^", ["abx"]),
    ("$|b", ["ab"]),
    (".*", ["anything at all", ""]),
    ("a*$", ["baaa", "aab"]),
]

CLASSES = [
    ("[a-c]+", ["xxcabd", "d"]),
    ("[^a-c]+", ["abxyc", "abc"]),
    ("[\\]\\-]+", ["a]-]b", "--"]),
    ("[[]", ["a[b"]),
    ("[a^]+", ["x^a^"]),
    ("[^^]", ["^^a"]),
    ("[.*+?(){}|$]+", ["ab(*.)|$c"]),
    ("[ -/]+", ["ab !/c"]),
    ("[\\\\]", ["a\\b"]),
    ("]-/", ["x]-/y"]),
    ("[0-9]+-[0-9]+", ["call 555-1234 now", "5-"]),
    ("[A-Za-z_][A-Za-z_0-9]*", ["  9lives _x1 y"]),
    ("[~-~]", ["a~"]),
    ("[ -~]*", ["printable ~!@#"]),
]


def pairs_input(pairs):
    return "".join(block(p, s) for p, s in pairs)


tests = [
    "",
    "".join(block(p, ["abc", ""]) if i % 3 == 0 else block(p, []) for i, p in enumerate(ERRORS)) + block("a|b", ["cab"]),
    pairs_input(POSIX),
    pairs_input(ANCHORS),
    pairs_input(CLASSES) + block("[z-a]|x", ["x"]),
    blocks(25, 2, 0.2, 4, 12),
    blocks(30, 3, 0.2, 5, 20),
    blocks(40, 4, 0.3, 4, 30),
    blocks(20, 5, 0.0, 6, 60),
    blocks(25, 5, 0.0, 20, 200) + block("(a|b|c|x| )*(abc|cx)", [subject(200, "abcx ") for _ in range(20)])
    + block("((a|b)*c(a|x)*)+$", [subject(200, "abc") for _ in range(20)]),
]
emit(__file__, tests)
