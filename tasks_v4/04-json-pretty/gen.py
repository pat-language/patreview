import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(404)
PLAIN = "abcxyzABZ019 _-+.,:;!?#$%&'()*<=>@[]^`{|}~/"
ESC = ['\\"', "\\\\", "\\/", "\\b", "\\f", "\\n", "\\r", "\\t"]
KEYS = ["a", "b", "B", "A", "ab", "a b", "_", "z9", "~", "\\/", "/x", "\\n", "\\t", "aa", "a\\\\",
        "Z", "key", "Key", "\\\"q", " sp", "0", "10", "9"]


def ws():
    return rng.choice(["", "", "", " ", " ", "\n", "  ", "\t", "\n  ", " \n\t "])


def string():
    n = rng.choice([0, 1, 3, 5, 8])
    return '"' + "".join(rng.choice(ESC) if rng.random() < 0.15 else rng.choice(PLAIN) for _ in range(n)) + '"'


def number():
    r = rng.random()
    if r < 0.1:
        return rng.choice(["0", "-0"])
    if r < 0.15:
        return str(rng.randint(10 ** 20, 10 ** 30)) if rng.random() < 0.5 else "-" + str(rng.randint(10 ** 20, 10 ** 30))
    return str(rng.randint(-1000, 100000))


def value(depth):
    r = rng.random()
    if depth > 0 and r < 0.25:
        n = rng.choice([0, 1, 2, 3, 4, 6])
        keys = rng.sample(KEYS, min(n, len(KEYS)))
        if not keys:
            return "{" + ws() + "}"
        return "{" + ",".join(ws() + '"' + k + '"' + ws() + ":" + ws() + value(depth - 1) + ws() for k in keys) + "}"
    if depth > 0 and r < 0.5:
        n = rng.choice([0, 1, 2, 3, 5])
        if n == 0:
            return "[" + ws() + "]"
        return "[" + ",".join(ws() + value(depth - 1) + ws() for _ in range(n)) + "]"
    if r < 0.7:
        return string()
    if r < 0.88:
        return number()
    return rng.choice(["true", "false", "null"])


def big(depth, width):
    if depth == 0:
        return value(1)
    if rng.random() < 0.5:
        keys = rng.sample(KEYS, width) + ["k%d" % rng.randint(0, 999) for _ in range(width)]
        keys = list(dict.fromkeys(keys))
        return "{" + ",".join(ws() + '"' + k + '":' + ws() + big(depth - 1, width) for k in keys) + ws() + "}"
    return "[" + ",".join(ws() + big(depth - 1, width) for _ in range(width)) + ws() + "]"


def document(depth):
    return ws() + value(depth) + ws()


INSERT = list(',]}[{:"\\.e0x\r\t-+ u') + ["\x01", "\x7f", "tru", "1.5"]


def mutate(text):
    k = rng.randrange(len(text) + 1)
    r = rng.random()
    if r < 0.3 and k < len(text):
        return text[:k] + text[k + 1:]
    if r < 0.6:
        return text[:k] + rng.choice(INSERT) + text[k:]
    if r < 0.85 and k < len(text):
        return text[:k] + rng.choice(INSERT) + text[k + 1:]
    return text[:k]


def dup_object():
    keys = rng.sample(KEYS, 4)
    k = rng.choice(keys)
    alias = {"\\/": "/", "/x": "\\/x"}.get(k, k)
    keys.insert(rng.randint(1, 4), alias)
    return "{" + ", ".join('"' + kk + '": ' + value(1) for kk in keys) + "}"


def finish(doc):
    """A document as lines with \\n; never containing a separator line."""
    if not doc.endswith("\n"):
        doc += "\n"
    assert "---" not in doc.split("\n"), doc
    return doc


def docs_input(docs):
    return "---\n".join(finish(d) if d else "" for d in docs)


def random_docs(n, depth, bad_rate):
    docs = []
    for _ in range(n):
        d = document(depth)
        r = rng.random()
        if r < bad_rate:
            while True:
                m = mutate(d.rstrip("\n"))
                if "---" not in m.split("\n"):
                    break
            d = m
        elif r < bad_rate + 0.05:
            d = dup_object()
        docs.append(d)
    return docs


EDGE = [
    "0", "-0", "-", "--1", "+1", "1e5", "1E5", "1.0", "-01", "00", "123456789012345678901234567890",
    "NaN", "Infinity", "nul", "nulll", "truefalse", "True", "[true false]", "[true,false,null]",
    '"\\u0041"', '"\\x"', '"\\/\\b\\f\\n\\r\\t\\"\\\\"', '"\x7f"', '"a\tb"', '"\x01"', "\"'single'\"",
    "[]", "{}", "[[]]", "[{}]", "[[[]]]", "[,]", "[1,,2]", "[1 2]", "{\"a\"}", "{\"a\":}", "{1:2}",
    "{\"a\":1,}", "{,}", "{\"a\" : 1 , \"b\" : 2 }", "\r\n[1]", "[1]\r", " \t [ \t1 ]", "\"abc", "[1",
    "{\"a\":[1,{\"b\":", "]", "}", ":", "\"\"", "{\"\": 0}", "[\"\", \"\"]", "x", "1 2", "[0 1]", "[01]",
    "[-]", "{\"a\":1}}", "[1]]", "{\"a\" 1}", "{\"a\":1 \"b\":2}", "[1.]", "[0e1]", "[-0.5]",
    "{\"a\":{\"a\":{\"a\":1}}}", "{\"x\":1,\"y\":{\"x\":2},\"x\":3}",
]

DUPS = [
    '{"a": 1, "a": 2}',
    '{"/": 1, "\\/": 2}',
    '{"a": {"b": 1}, "b": {"a": 1, "b": 2}, "a": 3}',
    '{"a": 1, "b": [1, 2], "a" 3}',
    '{"a": 1, "a": 2, "b" 3}',
    '{"a\\n": 1,\n"b": 2,\n   "a\\n": 3}',
    '{"k": 1, "k\\x": 2}',
    '[{"q": 1}, {"q": 2}, {"q": 3, "Q": 4, "q": 5}]',
    '{"t": "\\t", "\\t": 1, "\\u0009": 2}',
    '{"x": [1, 2.5], "x": 1}',
]

KEYDOCS = [
    "{" + ", ".join('"' + k + '": ' + str(i) for i, k in enumerate(KEYS)) + "}",
    '{"b": {"d": [1, [2, 3], {"e": []}], "c": {}}, "a": [[], [[]], [{}], "s"]}',
    '[[1, 2], [3, [4, [5, ["six", null]]]], {"z": [true], "y": {"x": {"w": false}}}]',
    '{"\\n\\t": "\\b\\f", " ": " ", "~~": "\\"\\\\\\/"}',
]


def deep(n):
    s = ""
    for i in range(n):
        s += '{"d%d": [' % i if i % 2 == 0 else "["
    s += "0"
    for i in reversed(range(n)):
        s += "]}" if i % 2 == 0 else "]"
    return s


tests = [
    "",
    docs_input(EDGE),
    "---\n" + docs_input(DUPS) + "---\n",
    docs_input(KEYDOCS + [deep(66), "[" * 100 + "]" * 100]),
    docs_input(random_docs(30, 2, 0.4)),
    docs_input(random_docs(40, 3, 0.5)),
    docs_input(random_docs(60, 4, 0.3)),
    docs_input(random_docs(120, 3, 0.6)),
    docs_input(random_docs(400, 2, 0.5)),
    docs_input([big(4, 6) for _ in range(5)] + [big(5, 4)]),
]
emit(__file__, tests)
