"""In-memory file system shell."""

def msg(code: int) -> str:
    """Error text for a code.

    code: the error code.
    returns: the message.
    """
    return match code:
        case 1: "No such file or directory"
        case 2: "Not a directory"
        case 3: "File exists"
        case 4: "Is a directory"
        case 5: "Device or resource busy"
        case 6: "Directory not empty"
        case _: "Invalid argument"

def fail(n: int, cmd: str, path: str, code: int) -> bool:
    """Print an error line.

    n: line number.
    cmd: command word.
    path: path reported.
    code: error code.
    returns: always false.
    """
    print(f"line {n}: {cmd}: {path}: {msg(code)}")
    return false

def bad(n: int) -> bool:
    """Print a bad command line.

    n: line number.
    returns: always false.
    """
    print(f"line {n}: bad command")
    return false

def comps(p: str) -> list[str]:
    """Components of a path.

    p: the path.
    returns: non-empty pieces.
    """
    return [c for c in p.split("/") if c != ""]

def valid_path(p: str) -> bool:
    """Whether a token is a valid path.

    p: the token.
    returns: true when valid.
    """
    if len(p) == 0 or p[0] == '-':
        return false
    for c in p:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '.' or c == '_' or c == '-' or c == '/'
        if not ok:
            return false
    return true

class Cr:
    """Result of the creating form.

    err: error code, 0 for none.
    dirn: the parent directory.
    name: the entry name, empty if none.
    target: existing target or -1.
    """
    err: int
    dirn: int
    name: str
    target: int

class Fs:
    """The file system.

    parent: parent id of each node.
    isdir: whether each node is a directory.
    content: file contents.
    kids: entries of each directory.
    names: name of each node.
    cwd: the working directory.
    """
    parent: list[int]
    isdir: list[bool]
    content: list[str]
    kids: list[dict[str, int]]
    names: list[str]
    cwd: int

    def walk(self, start: int, cs: list[str]) -> int:
        """Walk components.

        start: starting node.
        cs: components.
        returns: node id, or -1 / -2 on error.
        """
        var cur = start
        for c in cs:
            if not self.isdir[cur]:
                return -2
            if c == ".":
                continue
            if c == "..":
                cur = self.parent[cur]
            else:
                match self.kids[cur].get(c):
                    case Some(v):
                        cur = v
                    case None:
                        return -1
        return cur

    def start_of(self, p: str) -> int:
        """Starting node of a path.

        p: the path.
        returns: root or cwd.
        """
        if p.starts_with("/"):
            return 0
        return self.cwd

    def resolve(self, p: str) -> int:
        """Resolve a path.

        p: the path.
        returns: node id or negative error.
        """
        return self.walk(self.start_of(p), comps(p))

    def creating(self, p: str) -> Cr:
        """Creating form.

        p: the path.
        returns: the result.
        """
        cs = comps(p)
        st = self.start_of(p)
        n = len(cs)
        if n == 0 or cs[n - 1] == "." or cs[n - 1] == "..":
            t = self.walk(st, cs)
            if t < 0:
                return Cr(-t, 0, "", -1)
            return Cr(0, t, "", t)
        p2 = self.walk(st, cs[0:n - 1])
        if p2 < 0:
            return Cr(-p2, 0, "", -1)
        if not self.isdir[p2]:
            return Cr(2, 0, "", -1)
        last = cs[n - 1]
        tgt = self.kids[p2].get(last).unwrap_or(-1)
        return Cr(0, p2, last, tgt)

    def within(self, d: int, anc: int) -> bool:
        """Whether anc is d or an ancestor of d.

        d: the node.
        anc: the candidate ancestor.
        returns: true when so.
        """
        var cur = d
        while true:
            if cur == anc:
                return true
            if cur == 0:
                return false
            cur = self.parent[cur]
        return false

    def new_node(var self, par: int, name: str, dir: bool, text: str) -> int:
        """Create a detached node.

        par: parent id.
        name: node name.
        dir: directory or not.
        text: content.
        returns: the new id.
        """
        id = len(self.parent)
        self.parent.append(par)
        self.isdir.append(dir)
        self.content.append(text)
        self.kids.append({})
        self.names.append(name)
        return id

    def copy_node(var self, s: int, par: int, name: str) -> int:
        """Deep copy a node.

        s: source node.
        par: new parent.
        name: new name.
        returns: the copy's id.
        """
        d = self.isdir[s]
        txt = self.content[s]
        nid = self.new_node(par, name, d, txt)
        if d:
            ks = self.kids[s].keys()
            for nm in ks:
                child = self.kids[s][nm]
                c2 = self.copy_node(child, nid, nm)
                self.kids[nid].set(nm, c2)
        return nid

    def walk_tree(self, id: int, depth: int):
        """Print the tree below a node.

        id: the directory.
        depth: depth of its entries.
        """
        var indent = ""
        for _ in range(2 * depth):
            indent += " "
        for nm in sorted(self.kids[id].keys()):
            c = self.kids[id][nm]
            if self.isdir[c]:
                print(indent + nm + "/")
                self.walk_tree(c, depth + 1)
            else:
                print(indent + nm)

    def detach(var self, id: int):
        """Remove a node from its parent.

        id: the node.
        """
        self.kids[self.parent[id]].remove(self.names[id])

    def exec(var self, n: int, tokens: list[str]) -> bool:
        """Run one command line.

        n: line number.
        tokens: the tokens.
        returns: true on success.
        """
        cmd = tokens[0]
        var flag = ""
        var start = 1
        if len(tokens) > 1 and tokens[1].starts_with("-"):
            f = tokens[1]
            if (cmd == "mkdir" and f == "-p") or ((cmd == "rm" or cmd == "cp" or cmd == "rmdir") and f == "-r"):
                flag = f
                start = 2
            else:
                return bad(n)
        args = tokens[start:]
        var lo = 0
        var hi = 0
        match cmd:
            case "mkdir":
                lo = 1
                hi = 1
            case "touch":
                lo = 1
                hi = 1
            case "write":
                lo = 1
                hi = 1000000
            case "cat":
                lo = 1
                hi = 1
            case "ls":
                lo = 0
                hi = 1
            case "cd":
                lo = 1
                hi = 1
            case "pwd":
                lo = 0
                hi = 0
            case "rm":
                lo = 1
                hi = 1
            case "rmdir":
                lo = 1
                hi = 1
            case "mv":
                lo = 2
                hi = 2
            case "cp":
                lo = 2
                hi = 2
            case "tree":
                lo = 0
                hi = 0
            case _:
                return bad(n)
        if len(args) < lo or len(args) > hi:
            return bad(n)
        var npaths = len(args)
        if cmd == "write":
            npaths = 1
        for i in range(npaths):
            if not valid_path(args[i]):
                return bad(n)
        rec = flag != ""
        if cmd == "mkdir" and rec:
            p = args[0]
            cs = comps(p)
            var cur = self.start_of(p)
            for c in cs:
                if not self.isdir[cur]:
                    return fail(n, cmd, p, 2)
                if c == ".":
                    continue
                if c == "..":
                    cur = self.parent[cur]
                else:
                    match self.kids[cur].get(c):
                        case Some(v):
                            cur = v
                        case None:
                            nid = self.new_node(cur, c, true, "")
                            self.kids[cur].set(c, nid)
                            cur = nid
            if not self.isdir[cur]:
                return fail(n, cmd, p, 3)
            return true
        if cmd == "mkdir":
            p = args[0]
            cr = self.creating(p)
            if cr.err != 0:
                return fail(n, cmd, p, cr.err)
            if cr.target >= 0:
                return fail(n, cmd, p, 3)
            nid = self.new_node(cr.dirn, cr.name, true, "")
            self.kids[cr.dirn].set(cr.name, nid)
            return true
        if cmd == "touch":
            p = args[0]
            cr = self.creating(p)
            if cr.err != 0:
                return fail(n, cmd, p, cr.err)
            if cr.target < 0:
                nid = self.new_node(cr.dirn, cr.name, false, "")
                self.kids[cr.dirn].set(cr.name, nid)
            return true
        if cmd == "write":
            p = args[0]
            cr = self.creating(p)
            if cr.err != 0:
                return fail(n, cmd, p, cr.err)
            text = " ".join(args[1:])
            if cr.target >= 0:
                if self.isdir[cr.target]:
                    return fail(n, cmd, p, 4)
                self.content[cr.target] = text
            else:
                nid = self.new_node(cr.dirn, cr.name, false, text)
                self.kids[cr.dirn].set(cr.name, nid)
            return true
        if cmd == "cat":
            p = args[0]
            r = self.resolve(p)
            if r < 0:
                return fail(n, cmd, p, -r)
            if self.isdir[r]:
                return fail(n, cmd, p, 4)
            print(self.content[r])
            return true
        if cmd == "ls":
            var p = "."
            if len(args) == 1:
                p = args[0]
            r = self.resolve(p)
            if r < 0:
                return fail(n, cmd, p, -r)
            if self.isdir[r]:
                for nm in sorted(self.kids[r].keys()):
                    c = self.kids[r][nm]
                    if self.isdir[c]:
                        print(nm + "/")
                    else:
                        print(nm)
            else:
                print(self.names[r])
            return true
        if cmd == "cd":
            p = args[0]
            r = self.resolve(p)
            if r < 0:
                return fail(n, cmd, p, -r)
            if not self.isdir[r]:
                return fail(n, cmd, p, 2)
            self.cwd = r
            return true
        if cmd == "pwd":
            var parts: list[str] = []
            var cur = self.cwd
            while cur != 0:
                parts.append(self.names[cur])
                cur = self.parent[cur]
            var out = ""
            for i in range(len(parts) - 1, -1, -1):
                out += "/" + parts[i]
            if out == "":
                out = "/"
            print(out)
            return true
        if cmd == "tree":
            print("/")
            self.walk_tree(0, 1)
            return true
        if cmd == "rm":
            p = args[0]
            r = self.resolve(p)
            if r < 0:
                return fail(n, cmd, p, -r)
            if self.within(self.cwd, r):
                return fail(n, cmd, p, 5)
            if self.isdir[r] and not rec:
                return fail(n, cmd, p, 4)
            self.detach(r)
            return true
        if cmd == "rmdir":
            p = args[0]
            r = self.resolve(p)
            if r < 0:
                return fail(n, cmd, p, -r)
            if not self.isdir[r]:
                return fail(n, cmd, p, 2)
            if self.within(self.cwd, r):
                return fail(n, cmd, p, 5)
            if len(self.kids[r]) > 0:
                return fail(n, cmd, p, 6)
            self.detach(r)
            return true
        # mv and cp
        src = args[0]
        dst = args[1]
        s = self.resolve(src)
        if s < 0:
            return fail(n, cmd, src, -s)
        if cmd == "mv":
            if self.within(self.cwd, s):
                return fail(n, cmd, src, 5)
        else:
            if self.isdir[s] and not rec:
                return fail(n, cmd, src, 4)
        cr = self.creating(dst)
        if cr.err != 0:
            return fail(n, cmd, dst, cr.err)
        if s == 0:
            return fail(n, cmd, dst, 7)
        var dparent = cr.dirn
        var dname = cr.name
        var dtgt = cr.target
        if cr.target >= 0 and self.isdir[cr.target]:
            dparent = cr.target
            dname = self.names[s]
            dtgt = self.kids[dparent].get(dname).unwrap_or(-1)
        if dtgt == s:
            return fail(n, cmd, dst, 7)
        if self.isdir[s] and self.within(dparent, s):
            return fail(n, cmd, dst, 7)
        if dtgt >= 0:
            sd = self.isdir[s]
            dd = self.isdir[dtgt]
            if sd and dd:
                return fail(n, cmd, dst, 3)
            if sd and not dd:
                return fail(n, cmd, dst, 2)
            if dd:
                return fail(n, cmd, dst, 4)
        if cmd == "mv":
            self.detach(s)
            self.names[s] = dname
            self.parent[s] = dparent
            self.kids[dparent].set(dname, s)
        else:
            c2 = self.copy_node(s, dparent, dname)
            self.kids[dparent].set(dname, c2)
        return true

def make_fs() -> Fs:
    """Build an empty file system.

    returns: a file system with only the root.
    """
    var kd: list[dict[str, int]] = []
    kd.append({})
    return Fs([0], [true], [""], move kd, [""], 0)

def main() throws IoError:
    """Run the commands on stdin.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var fs = make_fs()
    var failed = false
    for i, line in enumerate(lines, 1):
        tokens = [w for w in line.split(" ") if w != ""]
        if len(tokens) == 0:
            continue
        if not fs.exec(i, tokens):
            failed = true
    if failed:
        exit(1)
