```pat
"""In-memory file system shell."""

def components(p: str) -> list[str]:
    """Split a path into its non-empty components.

    p: the path.
    returns: the components.
    """
    return [x for x in p.split("/") if x != ""]

def valid_path(s: str) -> bool:
    """Tell whether a token is a valid path.

    s: the token.
    returns: true if valid.
    """
    if len(s) == 0:
        return false
    if s[0] == '-':
        return false
    for c in s:
        good = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '.' or c == '_' or c == '-' or c == '/'
        if not good:
            return false
    return true

class Fs:
    """The file system arena.

    isdir: whether each node is a directory.
    names: each node's name.
    parent: each node's parent.
    content: each file's text.
    kids: each directory's entries.
    cwd: the working directory.
    """
    isdir: list[bool]
    names: list[str]
    parent: list[int]
    content: list[str]
    kids: list[dict[str, int]]
    cwd: int

    def add_node(var self, d: bool, name: str, par: int, text: str) -> int:
        """Append a node.

        d: directory flag.
        name: its name.
        par: its parent.
        text: its content.
        returns: the new id.
        """
        var m: dict[str, int] = {}
        self.isdir.append(d)
        self.names.append(name)
        self.parent.append(par)
        self.content.append(text)
        self.kids.append(move m)
        return len(self.isdir) - 1

    def resolve(self, start: int, comps: list[str]) -> (int, str):
        """Resolve components from a start node.

        start: the starting node.
        comps: the components.
        returns: node (or -1) and error message.
        """
        var cur = start
        for c in comps:
            if not self.isdir[cur]:
                return (-1, "Not a directory")
            if c == ".":
                continue
            if c == "..":
                cur = self.parent[cur]
                continue
            f = self.kids[cur].get(c).unwrap_or(-1)
            if f == -1:
                return (-1, "No such file or directory")
            cur = f
        return (cur, "")

    def start_of(self, path: str) -> int:
        """Starting node of a path.

        path: the path.
        returns: root or working directory.
        """
        if path[0] == '/':
            return 0
        return self.cwd

    def resolve_path(self, path: str) -> (int, str):
        """Resolve a whole path.

        path: the path.
        returns: node (or -1) and error message.
        """
        return self.resolve(self.start_of(path), components(path))

    def create_form(self, path: str) -> (int, int, str, str):
        """Apply the creating form.

        path: the path.
        returns: target or -1, parent dir, name, error.
        """
        comps = components(path)
        start = self.start_of(path)
        n = len(comps)
        if n == 0:
            return (start, -1, "", "")
        r = self.resolve(start, comps[0:n - 1])
        if r[1] != "":
            return (-1, -1, "", r[1])
        p = r[0]
        if not self.isdir[p]:
            return (-1, -1, "", "Not a directory")
        last = comps[n - 1]
        if last == ".":
            return (p, -1, "", "")
        if last == "..":
            return (self.parent[p], -1, "", "")
        t = self.kids[p].get(last).unwrap_or(-1)
        return (t, p, last, "")

    def busy(self, t: int) -> bool:
        """Tell if a node is the working directory or an ancestor.

        t: the node.
        returns: true if busy.
        """
        var cur = self.cwd
        while true:
            if cur == t:
                return true
            if cur == 0:
                break
            cur = self.parent[cur]
        return false

    def remove_node(var self, t: int):
        """Detach a node from its parent.

        t: the node.
        """
        par = self.parent[t]
        nm = self.names[t]
        discard = self.kids[par].remove(nm)

    def copy_node(var self, s: int, dp: int, dname: str) -> int:
        """Copy a node recursively.

        s: source node.
        dp: destination parent.
        dname: new name.
        returns: the new node.
        """
        d = self.isdir[s]
        text = self.content[s]
        nid = self.add_node(d, dname, dp, text)
        self.kids[dp].set(dname, nid)
        if d:
            ks = sorted(self.kids[s].keys())
            for k in ks:
                c = self.kids[s][k]
                x = self.copy_node(c, nid, k)
        return nid

    def tree(self, n: int, depth: int):
        """Print a subtree.

        n: the directory.
        depth: its depth.
        """
        ks = sorted(self.kids[n].keys())
        pad = "".join([" " for _ in range(2 * depth)])
        for k in ks:
            c = self.kids[n][k]
            if self.isdir[c]:
                print(pad + k + "/")
                self.tree(c, depth + 1)
            else:
                print(pad + k)

    def mkdir(var self, path: str, p: bool) -> str:
        """The mkdir command.

        path: the path.
        p: the -p flag.
        returns: error message or empty.
        """
        if not p:
            cf = self.create_form(path)
            if cf[3] != "":
                return cf[3]
            if cf[0] != -1:
                return "File exists"
            nid = self.add_node(true, cf[2], cf[1], "")
            self.kids[cf[1]].set(cf[2], nid)
            return ""
        var cur = self.start_of(path)
        for c in components(path):
            if not self.isdir[cur]:
                return "Not a directory"
            if c == ".":
                continue
            if c == "..":
                cur = self.parent[cur]
                continue
            f = self.kids[cur].get(c).unwrap_or(-1)
            if f == -1:
                nid = self.add_node(true, c, cur, "")
                self.kids[cur].set(c, nid)
                cur = nid
            else:
                cur = f
        if not self.isdir[cur]:
            return "File exists"
        return ""

    def touch_write(var self, path: str, text: str, is_write: bool) -> str:
        """The touch and write commands.

        path: the path.
        text: the new content.
        is_write: true for write.
        returns: error message or empty.
        """
        cf = self.create_form(path)
        if cf[3] != "":
            return cf[3]
        t = cf[0]
        if t == -1:
            nid = self.add_node(false, cf[2], cf[1], text)
            self.kids[cf[1]].set(cf[2], nid)
            return ""
        if is_write:
            if self.isdir[t]:
                return "Is a directory"
            self.content[t] = text
        return ""

    def transfer(var self, src: str, dst: str, is_mv: bool, rec: bool) -> (str, int):
        """The mv and cp commands.

        src: source path.
        dst: destination path.
        is_mv: true for mv.
        rec: the -r flag.
        returns: error message and which argument it concerns.
        """
        r = self.resolve_path(src)
        if r[1] != "":
            return (r[1], 0)
        s = r[0]
        if is_mv:
            if self.busy(s):
                return ("Device or resource busy", 0)
        elif self.isdir[s] and not rec:
            return ("Is a directory", 0)
        cf = self.create_form(dst)
        if cf[3] != "":
            return (cf[3], 1)
        var dp = 0
        var dname = ""
        var de = -1
        if cf[0] != -1 and self.isdir[cf[0]]:
            dp = cf[0]
            if s != 0:
                dname = self.names[s]
                de = self.kids[dp].get(dname).unwrap_or(-1)
        else:
            dp = cf[1]
            dname = cf[2]
            de = cf[0]
        if de != -1 and de == s:
            return ("Invalid argument", 1)
        if self.isdir[s]:
            var cur = dp
            while true:
                if cur == s:
                    return ("Invalid argument", 1)
                if cur == 0:
                    break
                cur = self.parent[cur]
        if de != -1:
            sd = self.isdir[s]
            dd = self.isdir[de]
            if (not sd) and dd:
                return ("Is a directory", 1)
            if sd and (not dd):
                return ("Not a directory", 1)
            if sd and dd:
                return ("File exists", 1)
        if is_mv:
            self.remove_node(s)
            self.names[s] = dname
            self.parent[s] = dp
            self.kids[dp].set(dname, s)
        else:
            x = self.copy_node(s, dp, dname)
        return ("", 0)

    def remove(var self, path: str, rec: bool, is_rmdir: bool) -> str:
        """The rm and rmdir commands.

        path: the path.
        rec: the -r flag.
        is_rmdir: true for rmdir.
        returns: error message or empty.
        """
        r = self.resolve_path(path)
        if r[1] != "":
            return r[1]
        t = r[0]
        if is_rmdir:
            if not self.isdir[t]:
                return "Not a directory"
            if self.busy(t):
                return "Device or resource busy"
            if len(self.kids[t]) > 0:
                return "Directory not empty"
        else:
            if self.busy(t):
                return "Device or resource busy"
            if self.isdir[t] and not rec:
                return "Is a directory"
        self.remove_node(t)
        return ""

    def pwd(self):
        """Print the working directory."""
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

    def ls(self, path: str) -> str:
        """The ls command.

        path: the path.
        returns: error message or empty.
        """
        r = self.resolve_path(path)
        if r[1] != "":
            return r[1]
        t = r[0]
        if not self.isdir[t]:
            print(self.names[t])
            return ""
        ks = sorted(self.kids[t].keys())
        for k in ks:
            c = self.kids[t][k]
            if self.isdir[c]:
                print(k + "/")
            else:
                print(k)
        return ""

    def cat(self, path: str) -> str:
        """The cat command.

        path: the path.
        returns: error message or empty.
        """
        r = self.resolve_path(path)
        if r[1] != "":
            return r[1]
        if self.isdir[r[0]]:
            return "Is a directory"
        print(self.content[r[0]])
        return ""

    def cd(var self, path: str) -> str:
        """The cd command.

        path: the path.
        returns: error message or empty.
        """
        r = self.resolve_path(path)
        if r[1] != "":
            return r[1]
        if not self.isdir[r[0]]:
            return "Not a directory"
        self.cwd = r[0]
        return ""

def run_line(fs: var Fs, line: str, n: int) -> bool:
    """Execute one line.

    fs: the file system.
    line: the line.
    n: its number.
    returns: true if the command failed.
    """
    toks = [w for w in line.split(" ") if w != ""]
    if len(toks) == 0:
        return false
    cmd = toks[0]
    var allowed = ""
    if cmd == "mkdir":
        allowed = "-p"
    elif cmd == "rm" or cmd == "cp":
        allowed = "-r"
    var args = toks[1:]
    var flag = false
    if allowed != "" and len(args) > 0 and args[0] == allowed:
        flag = true
        args = args[1:]
    var lo = 0
    var hi = 0
    var known = true
    if cmd == "mkdir" or cmd == "touch" or cmd == "cat" or cmd == "cd" or cmd == "rm" or cmd == "rmdir":
        lo = 1
        hi = 1
    elif cmd == "ls":
        lo = 0
        hi = 1
    elif cmd == "pwd" or cmd == "tree":
        lo = 0
        hi = 0
    elif cmd == "mv" or cmd == "cp":
        lo = 2
        hi = 2
    elif cmd == "write":
        lo = 1
        hi = 1000000
    else:
        known = false
    var good = known and len(args) >= lo and len(args) <= hi
    if good:
        var nv = len(args)
        if cmd == "write":
            nv = 1
        for i in range(nv):
            if not valid_path(args[i]):
                good = false
    if not good:
        print(f"line {n}: bad command")
        return true
    var msg = ""
    var which = 0
    if cmd == "mkdir":
        msg = fs.mkdir(args[0], flag)
    elif cmd == "touch":
        msg = fs.touch_write(args[0], "", false)
    elif cmd == "write":
        text = " ".join(args[1:])
        msg = fs.touch_write(args[0], text, true)
    elif cmd == "cat":
        msg = fs.cat(args[0])
    elif cmd == "ls":
        var p = "."
        if len(args) > 0:
            p = args[0]
        msg = fs.ls(p)
        which = 0
    elif cmd == "cd":
        msg = fs.cd(args[0])
    elif cmd == "pwd":
        fs.pwd()
    elif cmd == "rm":
        msg = fs.remove(args[0], flag, false)
    elif cmd == "rmdir":
        msg = fs.remove(args[0], false, true)
    elif cmd == "mv":
        res = fs.transfer(args[0], args[1], true, false)
        msg = res[0]
        which = res[1]
    elif cmd == "cp":
        res = fs.transfer(args[0], args[1], false, flag)
        msg = res[0]
        which = res[1]
    elif cmd == "tree":
        print("/")
        fs.tree(0, 1)
    if msg != "":
        var shown = "."
        if len(args) > 0:
            shown = args[which]
        print(f"line {n}: {cmd}: {shown}: {msg}")
        return true
    return false

def main() throws IoError:
    """Read commands from stdin and run them.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var rootd: dict[str, int] = {}
    var kd: list[dict[str, int]] = []
    kd.append(move rootd)
    var fs = Fs([true], [""], [0], [""], move kd, 0)
    var failed = false
    for i, line in enumerate(lines, 1):
        if run_line(fs, line, i):
            failed = true
    if failed:
        exit(1)
```