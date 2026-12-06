import re
import sys

PATH = re.compile(r"[A-Za-z0-9._/-]+")


class FsError(Exception):
    def __init__(self, path, msg):
        self.path, self.msg = path, msg


class Node:
    def __init__(self, name, parent, is_dir, content=""):
        self.name, self.parent, self.is_dir, self.content = name, parent, is_dir, content
        self.children = {} if is_dir else None

    def within(self, other):
        """True if self is other or one of its descendants."""
        n = self
        while n is not None:
            if n is other:
                return True
            n = n.parent
        return False

    def copy(self, name, parent):
        n = Node(name, parent, self.is_dir, self.content)
        if self.is_dir:
            n.children = {k: c.copy(k, n) for k, c in self.children.items()}
        return n


class Fs:
    def __init__(self):
        self.root = Node("", None, True)
        self.root.parent = None
        self.cwd = self.root

    def walk(self, path, comps):
        cur = self.root if path.startswith("/") else self.cwd
        for c in comps:
            if not cur.is_dir:
                raise FsError(path, "Not a directory")
            if c == "..":
                cur = cur.parent or cur
            elif c != ".":
                if c not in cur.children:
                    raise FsError(path, "No such file or directory")
                cur = cur.children[c]
        return cur

    def resolve(self, path):
        return self.walk(path, [c for c in path.split("/") if c])

    def locate(self, path):
        """(parent directory, last name, existing node or None); last is None for /, ., .."""
        comps = [c for c in path.split("/") if c]
        parent = self.walk(path, comps[:-1])
        if not parent.is_dir:
            raise FsError(path, "Not a directory")
        if not comps or comps[-1] in (".", ".."):
            node = self.walk(path, comps)
            return node, None, node
        return parent, comps[-1], parent.children.get(comps[-1])

    def busy(self, node, path):
        if self.cwd.within(node):
            raise FsError(path, "Device or resource busy")

    def mkdir(self, path, parents):
        if not parents:
            parent, name, node = self.locate(path)
            if node:
                raise FsError(path, "File exists")
            parent.children[name] = Node(name, parent, True)
            return
        cur = self.root if path.startswith("/") else self.cwd
        for c in [c for c in path.split("/") if c]:
            if not cur.is_dir:
                raise FsError(path, "Not a directory")
            if c == "..":
                cur = cur.parent or cur
            elif c != ".":
                if c not in cur.children:
                    cur.children[c] = Node(c, cur, True)
                cur = cur.children[c]
        if not cur.is_dir:
            raise FsError(path, "File exists")

    def write(self, path, text, create_only):
        parent, name, node = self.locate(path)
        if node is None:
            parent.children[name] = node = Node(name, parent, False)
        elif create_only:
            return
        if node.is_dir:
            raise FsError(path, "Is a directory")
        node.content = text

    def remove(self, path, recursive, rmdir):
        node = self.resolve(path)
        if rmdir and not node.is_dir:
            raise FsError(path, "Not a directory")
        self.busy(node, path)
        if node.is_dir and not recursive and not rmdir:
            raise FsError(path, "Is a directory")
        if rmdir and node.children:
            raise FsError(path, "Directory not empty")
        del node.parent.children[node.name]

    def transfer(self, src, dst, move, recursive):
        s = self.resolve(src)
        if move:
            self.busy(s, src)
        elif s.is_dir and not recursive:
            raise FsError(src, "Is a directory")
        parent, name, node = self.locate(dst)
        if node is not None and node.is_dir:
            parent, name = node, s.name
        final = parent.children.get(name)
        if final is s or (s.is_dir and parent.within(s)):
            raise FsError(dst, "Invalid argument")
        if final is not None:
            if final.is_dir:
                raise FsError(dst, "File exists" if s.is_dir else "Is a directory")
            if s.is_dir:
                raise FsError(dst, "Not a directory")
        if move:
            del s.parent.children[s.name]
            s.name, s.parent = name, parent
            parent.children[name] = s
        else:
            parent.children[name] = s.copy(name, parent)

    def pwd(self):
        parts, n = [], self.cwd
        while n.parent is not None:
            parts.append(n.name)
            n = n.parent
        return "/" + "/".join(reversed(parts))

    def tree(self, node, depth, out):
        for k in sorted(node.children):
            c = node.children[k]
            out.append("  " * depth + k + ("/" if c.is_dir else ""))
            if c.is_dir:
                self.tree(c, depth + 1, out)


def run(fs, toks, out):
    cmd, args = toks[0], toks[1:]
    flag = args[0] if args and args[0] in ("-p", "-r") else None
    paths = args[1:] if flag else args
    allowed = {"mkdir": "-p", "rm": "-r", "cp": "-r"}
    if flag and allowed.get(cmd) != flag:
        return False
    nargs = {"mkdir": [1], "touch": [1], "cat": [1], "ls": [0, 1], "cd": [1], "pwd": [0], "rm": [1],
             "rmdir": [1], "mv": [2], "cp": [2], "tree": [0]}
    if cmd == "write":
        if len(args) < 1 or not PATH.fullmatch(args[0]) or args[0].startswith("-"):
            return False
        fs.write(args[0], " ".join(args[1:]), False)
        return True
    if cmd not in nargs or len(paths) not in nargs[cmd]:
        return False
    if not all(PATH.fullmatch(p) and not p.startswith("-") for p in paths):
        return False
    if cmd == "mkdir":
        fs.mkdir(paths[0], flag is not None)
    elif cmd == "touch":
        fs.write(paths[0], "", True)
    elif cmd == "cat":
        node = fs.resolve(paths[0])
        if node.is_dir:
            raise FsError(paths[0], "Is a directory")
        out.append(node.content)
    elif cmd == "ls":
        node = fs.resolve(paths[0] if paths else ".")
        if node.is_dir:
            out.extend(k + ("/" if c.is_dir else "") for k, c in sorted(node.children.items()))
        else:
            out.append(node.name)
    elif cmd == "cd":
        node = fs.resolve(paths[0])
        if not node.is_dir:
            raise FsError(paths[0], "Not a directory")
        fs.cwd = node
    elif cmd == "pwd":
        out.append(fs.pwd())
    elif cmd in ("rm", "rmdir"):
        fs.remove(paths[0], flag is not None, cmd == "rmdir")
    elif cmd in ("mv", "cp"):
        fs.transfer(paths[0], paths[1], cmd == "mv", flag is not None)
    else:
        out.append("/")
        fs.tree(fs.root, 1, out)
    return True


def main():
    sys.setrecursionlimit(10000)
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    fs, out, failed = Fs(), [], False
    for no, line in enumerate(lines, 1):
        toks = line.split()
        if not toks:
            continue
        try:
            if not run(fs, toks, out):
                out.append(f"line {no}: bad command")
                failed = True
        except FsError as e:
            out.append(f"line {no}: {toks[0]}: {e.path}: {e.msg}")
            failed = True
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
