import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref

rng = random.Random(2020)
BAD = ["ls -r", "mkdir", "mkdir -r a", "mkdir -p", "cd", "cd a b", "pwd x", "tree x", "rm", "rm -p a",
       "rm -r", "rmdir -r a", "mv a", "mv -r a b", "cp a", "cp -r a", "cp -x a b", "touch", "cat", "write",
       "write -r x", "LS", "dir", "mkdir a*b", "touch -a", "cat a b", "mkdir --p a", "ls a b", "mkdir -p -p a",
       "rm -r -r a", "touch a~", "move a b", "mkdir a\\b"]


def nodes(fs):
    out, stack = [], [fs.root]
    while stack:
        n = stack.pop()
        out.append(n)
        if n.is_dir:
            stack.extend(n.children[k] for k in sorted(n.children))
    return out


def abspath(n):
    parts = []
    while n.parent is not None:
        parts.append(n.name)
        n = n.parent
    return list(reversed(parts))


def express(fs, comps, absolute):
    """Write a component list as a path, with optional noise (./, extra slashes)."""
    cs = []
    for c in comps:
        if rng.random() < 0.05:
            cs.append(".")
        cs.append(c)
    s = "/".join(cs)
    if rng.random() < 0.1 and len(cs) > 1:
        s = s.replace("/", "//", 1)
    if absolute:
        s = "/" + s
    if rng.random() < 0.08 and s:
        s += "/"
    return s or "."


def path_to(fs, node):
    target = abspath(node)
    if rng.random() < 0.4:
        return express(fs, target, True)
    here = abspath(fs.cwd)
    k = 0
    while k < len(here) and k < len(target) and here[k] == target[k]:
        k += 1
    if rng.random() < 0.15 and k > 0:
        k -= 1
    return express(fs, [".."] * (len(here) - k) + target[k:], False)


def some_path(fs, names, kind=None):
    pool = [n for n in nodes(fs) if kind is None or n.is_dir == (kind == "dir")]
    r = rng.random()
    base = rng.choice(pool) if pool else fs.root
    if r < 0.6:
        return path_to(fs, base)
    if r < 0.85:
        d = base if base.is_dir else base.parent
        p = path_to(fs, d)
        return (p.rstrip("/") + "/" if p not in (".", "/") else ("" if p == "." else "/")) + rng.choice(names)
    if r < 0.93:
        return path_to(fs, base).rstrip("/") + "/" + rng.choice(names) + "/" + rng.choice(names)
    return rng.choice(["/", ".", "..", "../..", "/..", "/../.", "..//" + rng.choice(names)])


def command(fs, names, size_cap):
    r = rng.random()
    p = lambda kind=None: some_path(fs, names, kind)
    if r < 0.02:
        return rng.choice(BAD)
    if r < 0.12:
        return f"mkdir {p('dir')}"
    if r < 0.18:
        return f"mkdir -p {p('dir')}/{rng.choice(names)}" if rng.random() < 0.5 else f"mkdir -p {p()}"
    if r < 0.25:
        return f"touch {p()}"
    if r < 0.33:
        words = " ".join(rng.choice(["hello", "x", "42", "a-b", "!?", "Hi", "q"]) for _ in range(rng.randint(0, 4)))
        return f"write {p()} {words}".rstrip()
    if r < 0.40:
        return f"cat {p('file')}"
    if r < 0.46:
        return "ls" if rng.random() < 0.3 else f"ls {p()}"
    if r < 0.55:
        return f"cd {p('dir')}"
    if r < 0.58:
        return "pwd"
    if r < 0.64:
        return f"rm {rng.choice(['', '-r '])}{p()}"
    if r < 0.68:
        return f"rmdir {p('dir')}"
    if r < 0.82:
        return f"mv {p()} {p()}"
    if r < 0.95:
        flag = "-r " if rng.random() < 0.7 and len(nodes(fs)) < size_cap else ""
        return f"cp {flag}{p()} {p()}"
    return "tree"


def session(n, names, size_cap, tree_rate=0.0):
    fs, lines, out = ref.Fs(), [], []
    for _ in range(n):
        line = command(fs, names, size_cap)
        if line == "tree" and rng.random() > tree_rate:
            line = "pwd"
        try:
            ref.run(fs, line.split(), out)
        except ref.FsError:
            pass
        lines.append(rng.choice(["", "", " "]) + line.replace(" ", rng.choice([" ", " ", "  "])))
    lines.append("tree")
    return "".join(l + "\n" for l in lines)


def lines(ls):
    return "".join(l + "\n" for l in ls)


tests = [
    "",
    lines(BAD + ["", "   ", "pwd", "tree"]),
    lines(["cd ..", "pwd", "cd /../..//.", "pwd", "mkdir a", "mkdir a/b/", "touch a//f", "cd a/f",
           "cd a/f/", "cd a/f/.", "cd a/f/..", "cat a/f/", "cat a/f/x", "ls a/f/", "ls a/f/zz", "ls a/zz/f",
           "cd a/b", "pwd", "cd ../../..", "pwd", "cd /a/./b/../b//", "pwd", "ls ..", "ls ../f", "ls /",
           "cd ..", "cd b/../../a/f/../b", "pwd", "cd /", "mkdir ...", "mkdir .x", "mkdir -", "touch a-b",
           "mkdir _.-", "ls", "cd ...", "pwd", "cd /", "touch .", "touch /", "touch ..", "write . x",
           "write a/f/x y", "write a/zz/y z", "ls /a/f/..", "tree"]),
    lines(["mkdir -p d1/d2", "touch d1/f", "write d1/g g-text", "mkdir e", "mv zz e", "mv d1/zz/q e",
           "mv d1 zz/q", "mv d1 d1/f/q", "mv d1 d1", "mv d1 d1/d2", "mv d1 d1/new", "mv d1/d2 d1",
           "mv d1/d2 .", "mv d1 /", "mv d1/f d1/g", "cat d1/g", "ls d1", "touch d1/f", "mkdir d1/d2/f",
           "mv d1/f d1/d2", "mkdir e/d2", "mv d1/d2 e", "touch e/x", "mkdir d1/x", "mv d1/x e",
           "mv d1/x e/x", "mv d1/x e/x/", "mv e/x d1/x", "cp d1 e", "cp e/x e/x", "cp e/x e", "cp -r e e",
           "cp -r e e/d2", "cp -r e e/new", "cp -r d1 e/d2", "cp -r d1 e/d2/sub", "cp -r d1 e/d2/sub",
           "cp d1/g e/d2/sub", "cp d1/g e/d2/sub/f", "cat e/d2/sub/f", "cp -r / /root2", "cp / x",
           "mv d1 e/d2/sub/x", "mv d1/x/y z", "cd e/d2", "mv /e /f", "mv . /f", "mv .. /f", "mv / /f",
           "cp -r . copy", "cp -r .. copy", "cd /", "mv e/d2 f", "mv f/sub/g f/sub/renamed", "tree"]),
    lines(["mkdir -p a/b/c", "touch a/b/file", "cd a/b", "rm .", "rm -r .", "rm -r ..", "rm /", "rm -r /",
           "rmdir .", "rmdir /", "rmdir c/..", "rmdir file", "rmdir zz", "rm zz", "rm c/zz", "rm file/x",
           "rm c", "rmdir c", "ls", "rm file", "ls", "cd /", "rmdir a", "rmdir a/b", "rm a", "rm -r a/b/",
           "ls a", "rm -r a", "ls", "mkdir x", "cd x", "rm -r /x", "rmdir ../x", "mv /x /y", "cp -r /x /y",
           "pwd", "cd ..", "rmdir x", "pwd", "tree"]),
    lines(["mkdir -p p/q/r", "mkdir -p p/q/r", "mkdir -p ./p//q/../q2/", "touch p/f", "mkdir -p p/f",
           "mkdir -p p/f/g", "mkdir -p p/n1/n2/../n3/../../f/x", "mkdir -p p/m1/m2/f", "touch p/m1/m2/f/x",
           "mkdir -p /", "mkdir -p .", "mkdir -p ..", "mkdir /", "mkdir ..", "mkdir p/q", "write p/f one  two",
           "cat p/f", "write p/f", "cat p/f", "write p/new a  b   c", "cat p/new", "write p/q x", "write p/q/",
           "touch p/new", "cat p/new", "touch p/q", "write p/zz/w x", "touch p/f/x", "cat p", "cat /",
           "write w ''\"x\" $A", "cat w", "ls p", "ls p/f", "ls p/q/r", "tree"]),
    session(60, ["a", "b", "c", "f"], 200, 0.5),
    session(400, ["a", "b", "c", "d", "e", "f.txt", "g"], 400, 0.1),
    session(4000, ["x", "y", "z", "w", "v", "u", "t1", "t2", "Data", "data"], 1500, 0.002),
    session(20000, [f"n{i}" for i in range(15)] + ["N", "_", ".hidden", "..."], 1200, 0.0005),
]
emit(__file__, tests)
