```python
import sys

class N:
    __slots__ = ("d", "ch", "parent", "name", "content")
    def __init__(self, d, parent, name, content=""):
        self.d = d
        self.ch = {} if d else None
        self.parent = parent
        self.name = name
        self.content = content

class E(Exception):
    pass

root = N(True, None, "")
root.parent = root
cwd = root
VALID = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-/")

def validp(t):
    return t != "" and t[0] != "-" and all(c in VALID for c in t)

def comps_of(p):
    return [c for c in p.split("/") if c != ""]

def start_of(p):
    return root if p[0] == "/" else cwd

def walk(comps, cur):
    for c in comps:
        if not cur.d:
            raise E("Not a directory")
        if c == ".":
            continue
        if c == "..":
            cur = cur.parent
        else:
            nx = cur.ch.get(c)
            if nx is None:
                raise E("No such file or directory")
            cur = nx
    return cur

def resolve(p):
    return walk(comps_of(p), start_of(p))

def create(p):
    comps = comps_of(p)
    st = start_of(p)
    if not comps or comps[-1] in (".", ".."):
        return None, None, walk(comps, st)
    parent = walk(comps[:-1], st)
    if not parent.d:
        raise E("Not a directory")
    return parent, comps[-1], parent.ch.get(comps[-1])

def busy(t):
    x = cwd
    while True:
        if x is t:
            return True
        if x is root:
            return False
        x = x.parent

def copy_node(src, parent, name):
    top = N(src.d, parent, name, src.content)
    stack = [(src, top)]
    while stack:
        s, c = stack.pop()
        if s.d:
            for k, v in s.ch.items():
                nc = N(v.d, c, k, v.content)
                c.ch[k] = nc
                if v.d:
                    stack.append((v, nc))
    return top

def pwd():
    names = []
    x = cwd
    while x is not root:
        names.append(x.name)
        x = x.parent
    return "/" + "/".join(reversed(names))

out = []
fail = False

def run(tokens):
    global cwd
    cmd = tokens[0]
    args = tokens[1:]
    flag = None
    flags = {"mkdir": "-p", "rm": "-r", "cp": "-r"}
    if args and args[0] in ("-p", "-r"):
        if flags.get(cmd) == args[0]:
            flag = args[0]
            args = args[1:]
        else:
            raise ValueError
    if cmd == "write":
        if not args or not validp(args[0]):
            raise ValueError
    else:
        if not all(validp(a) for a in args):
            raise ValueError
    counts = {"mkdir": (1, 1), "touch": (1, 1), "cat": (1, 1), "ls": (0, 1), "cd": (1, 1),
              "pwd": (0, 0), "rm": (1, 1), "rmdir": (1, 1), "mv": (2, 2), "cp": (2, 2),
              "tree": (0, 0)}
    if cmd == "write":
        pass
    elif cmd in counts:
        lo, hi = counts[cmd]
        if not (lo <= len(args) <= hi):
            raise ValueError
    else:
        raise ValueError
    path = args[0] if args else None
    try:
        if cmd == "mkdir":
            if flag:
                cur = start_of(path)
                for c in comps_of(path):
                    if not cur.d:
                        raise E("Not a directory")
                    if c == ".":
                        continue
                    if c == "..":
                        cur = cur.parent
                        continue
                    nx = cur.ch.get(c)
                    if nx is None:
                        nx = N(True, cur, c)
                        cur.ch[c] = nx
                    cur = nx
                if not cur.d:
                    raise E("File exists")
            else:
                parent, name, t = create(path)
                if t is not None:
                    raise E("File exists")
                parent.ch[name] = N(True, parent, name)
        elif cmd == "touch":
            parent, name, t = create(path)
            if t is None:
                parent.ch[name] = N(False, parent, name)
        elif cmd == "write":
            parent, name, t = create(path)
            if t is not None and t.d:
                raise E("Is a directory")
            content = " ".join(args[1:])
            if t is None:
                t = N(False, parent, name)
                parent.ch[name] = t
            t.content = content
        elif cmd == "cat":
            t = resolve(path)
            if t.d:
                raise E("Is a directory")
            out.append(t.content)
        elif cmd == "ls":
            t = resolve(path if path else ".")
            if t.d:
                for k in sorted(t.ch):
                    out.append(k + "/" if t.ch[k].d else k)
            else:
                out.append(t.name)
        elif cmd == "cd":
            t = resolve(path)
            if not t.d:
                raise E("Not a directory")
            cwd = t
        elif cmd == "pwd":
            out.append(pwd())
        elif cmd == "rm":
            t = resolve(path)
            if busy(t):
                raise E("Device or resource busy")
            if t.d and not flag:
                raise E("Is a directory")
            del t.parent.ch[t.name]
        elif cmd == "rmdir":
            t = resolve(path)
            if not t.d:
                raise E("Not a directory")
            if busy(t):
                raise E("Device or resource busy")
            if t.ch:
                raise E("Directory not empty")
            del t.parent.ch[t.name]
        elif cmd == "tree":
            out.append("/")
            stack = [(root, 0)]
            # iterative DFS
            stack = [(root.ch[k], 1) for k in sorted(root.ch, reverse=True)]
            while stack:
                n, dep = stack.pop()
                out.append("  " * dep + n.name + ("/" if n.d else ""))
                if n.d:
                    for k in sorted(n.ch, reverse=True):
                        stack.append((n.ch[k], dep + 1))
        else:  # mv, cp
            src_p, dst_p = args
            try:
                src = resolve(src_p)
                if cmd == "mv":
                    if busy(src):
                        raise E("Device or resource busy")
                else:
                    if src.d and not flag:
                        raise E("Is a directory")
            except E as e:
                raise E(str(e), src_p)
            try:
                parent, name, t = create(dst_p)
                if src is root:
                    raise E("Invalid argument")
                if t is not None and t.d:
                    dparent = t
                    dname = src.name
                    existing = t.ch.get(dname)
                else:
                    dparent = parent
                    dname = name
                    existing = t
                if existing is src:
                    raise E("Invalid argument")
                if src.d:
                    x = dparent
                    while True:
                        if x is src:
                            raise E("Invalid argument")
                        if x is root:
                            break
                        x = x.parent
                if existing is not None:
                    if not src.d:
                        if existing.d:
                            raise E("Is a directory")
                    else:
                        if not existing.d:
                            raise E("Not a directory")
                        raise E("File exists")
            except E as e:
                raise E(str(e), dst_p)
            if cmd == "mv":
                del src.parent.ch[src.name]
                dparent.ch[dname] = src
                src.parent = dparent
                src.name = dname
            else:
                dparent.ch[dname] = copy_node(src, dparent, dname)
    except E as e:
        if len(e.args) == 2:
            raise E(e.args[0], e.args[1])
        raise E(e.args[0], path)

def main():
    global fail
    data = sys.stdin.read().split("\n")
    for i, line in enumerate(data, 1):
        tokens = line.split()
        if not tokens:
            continue
        try:
            run(tokens)
        except ValueError:
            fail = True
            out.append("line %d: bad command" % i)
        except E as e:
            fail = True
            out.append("line %d: %s: %s: %s" % (i, tokens[0], e.args[1], e.args[0]))
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(1 if fail else 0)

main()
```