"""In-memory file system shell."""

class Node:
    """A file system node stored in an arena.

    dir: true for a directory.
    content: file text.
    parent: parent node id (root is its own parent).
    name: entry name.
    kids: child name to node id.
    """
    dir: bool
    content: str
    parent: int
    name: str
    kids: dict[str, int]

def valid_path(p: str) -> bool:
    """Check path token syntax.

    p: the token.
    returns: true when it is a path.
    """
    if len(p) == 0 or p[0] == '-':
        return false
    for c in p:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '.' or c == '_' or c == '-' or c == '/'
        if not ok:
            return false
    return true

def comps_of(p: str) -> list[str]:
    """Split a path into components.

    p: the path.
    returns: non-empty pieces.
    """
    return [x for x in p.split("/") if x != ""]

def start_of(p: str, cwd: int) -> int:
    """Starting directory of a path.

    p: the path.
    cwd: working directory id.
    returns: root or cwd.
    """
    if p[0] == '/':
        return 0
    return cwd

def walk(nodes: list[Node], start: int, comps: list[str]) -> (int, str):
    """Resolve components.

    nodes: the arena.
    start: starting node.
    comps: components.
    returns: node id and error message (empty if fine).
    """
    var cur = start
    for c in comps:
        if not nodes[cur].dir:
            return (cur, "Not a directory")
        if c == ".":
            continue
        if c == "..":
            cur = nodes[cur].parent
            continue
        match nodes[cur].kids.get(c):
            case Some(k):
                cur = k
            case None:
                return (cur, "No such file or directory")
    return (cur, "")

def resolve(nodes: list[Node], p: str, cwd: int) -> (int, str):
    """Resolve a path.

    nodes: the arena.
    p: the path.
    cwd: working directory.
    returns: node id and error.
    """
    return walk(nodes, start_of(p, cwd), comps_of(p))

def creating(nodes: list[Node], p: str, cwd: int) -> (int, str, int, str):
    """Creating form of a path.

    nodes: the arena.
    p: the path.
    cwd: working directory.
    returns: parent id, new name, target id (-1 none), error.
    """
    st = start_of(p, cwd)
    cs = comps_of(p)
    if len(cs) == 0:
        return (st, "", st, "")
    last = cs[len(cs) - 1]
    r = walk(nodes, st, cs[0:len(cs) - 1])
    if r[1] != "":
        return (0, "", -1, r[1])
    par = r[0]
    if not nodes[par].dir:
        return (0, "", -1, "Not a directory")
    if last == ".":
        return (par, "", par, "")
    if last == "..":
        pp = nodes[par].parent
        return (pp, "", pp, "")
    return (par, last, nodes[par].kids.get(last).unwrap_or(-1), "")

def is_busy(nodes: list[Node], t: int, cwd: int) -> bool:
    """Is t the working directory or an ancestor.

    nodes: the arena.
    t: node.
    cwd: working directory.
    returns: true if busy.
    """
    var cur = cwd
    while true:
        if cur == t:
            return true
        if cur == 0:
            return false
        cur = nodes[cur].parent
    return false

def new_node(nodes: var list[Node], dir: bool, content: str, parent: int, name: str) -> int:
    """Create and attach a node.

    nodes: the arena.
    dir: directory flag.
    content: file text.
    parent: parent id.
    name: entry name.
    returns: new id.
    """
    id = len(nodes)
    nodes.append(Node(dir, content, parent, name, {}))
    nodes[parent].kids.set(name, id)
    return id

def copy_node(nodes: var list[Node], src: int, parent: int, name: str) -> int:
    """Deep copy a node under a parent.

    nodes: the arena.
    src: source id.
    parent: new parent.
    name: new name.
    returns: new id.
    """
    isdir = nodes[src].dir
    text = nodes[src].content
    id = new_node(nodes, isdir, text, parent, name)
    if isdir:
        for kv in nodes[src].kids.items():
            copy_node(nodes, kv[1], id, kv[0])
    return id

def pwd_of(nodes: list[Node], cwd: int) -> str:
    """Absolute path of a directory.

    nodes: the arena.
    cwd: directory id.
    returns: the path.
    """
    var parts: list[str] = []
    var cur = cwd
    while cur != 0:
        parts.append(nodes[cur].name)
        cur = nodes[cur].parent
    if len(parts) == 0:
        return "/"
    var out = ""
    for i in range(len(parts) - 1, -1, -1):
        out += "/" + parts[i]
    return out

def show_tree(nodes: list[Node], id: int, depth: int):
    """Print the subtree entries.

    nodes: the arena.
    id: directory id.
    depth: depth of its entries.
    """
    for n in sorted(nodes[id].kids.keys()):
        k = nodes[id].kids[n]
        pad = format("", f"<{2 * depth}")
        if nodes[k].dir:
            print(f"{pad}{n}/")
            show_tree(nodes, k, depth + 1)
        else:
            print(f"{pad}{n}")

def run(nodes: var list[Node], cwd: var int, toks: list[str], n: int) -> bool:
    """Run one command.

    nodes: the arena.
    cwd: working directory.
    toks: tokens.
    n: line number.
    returns: true on success.
    """
    cmd = toks[0]
    var args = toks[1:]
    var flag = ""
    var allowed = ""
    if cmd == "mkdir":
        allowed = "-p"
    elif cmd == "rm" or cmd == "cp":
        allowed = "-r"
    if len(args) > 0 and args[0][0] == '-':
        if args[0] == allowed:
            flag = allowed
            args = args[1:]
        else:
            print(f"line {n}: bad command")
            return false
    var need = -1
    var maxn = -1
    if cmd == "mkdir" or cmd == "touch" or cmd == "cat" or cmd == "cd" or cmd == "rm" or cmd == "rmdir":
        need = 1
        maxn = 1
    elif cmd == "ls":
        need = 0
        maxn = 1
    elif cmd == "pwd" or cmd == "tree":
        need = 0
        maxn = 0
    elif cmd == "mv" or cmd == "cp":
        need = 2
        maxn = 2
    elif cmd == "write":
        need = 1
        maxn = 100000000
    if need < 0 or len(args) < need or len(args) > maxn:
        print(f"line {n}: bad command")
        return false
    var npaths = len(args)
    if cmd == "write":
        npaths = 1
    for i in range(npaths):
        if not valid_path(args[i]):
            print(f"line {n}: bad command")
            return false
    var err = ""
    var bad = ""
    if len(args) > 0:
        bad = args[0]
    if cmd == "pwd":
        print(pwd_of(nodes, cwd))
    elif cmd == "tree":
        print("/")
        show_tree(nodes, 0, 1)
    elif cmd == "mkdir" and flag == "-p":
        var cur = start_of(args[0], cwd)
        for c in comps_of(args[0]):
            if not nodes[cur].dir:
                err = "Not a directory"
                break
            if c == ".":
                continue
            if c == "..":
                cur = nodes[cur].parent
                continue
            match nodes[cur].kids.get(c):
                case Some(k):
                    cur = k
                case None:
                    cur = new_node(nodes, true, "", cur, c)
        if err == "" and not nodes[cur].dir:
            err = "File exists"
    elif cmd == "mkdir" or cmd == "touch" or cmd == "write":
        r = creating(nodes, args[0], cwd)
        err = r[3]
        if err == "":
            t = r[2]
            if cmd == "mkdir":
                if t >= 0:
                    err = "File exists"
                else:
                    new_node(nodes, true, "", r[0], r[1])
            elif cmd == "touch":
                if t < 0:
                    new_node(nodes, false, "", r[0], r[1])
            else:
                text = " ".join(args[1:])
                if t >= 0 and nodes[t].dir:
                    err = "Is a directory"
                elif t >= 0:
                    nodes[t].content = text
                else:
                    new_node(nodes, false, text, r[0], r[1])
    elif cmd == "cat" or cmd == "ls" or cmd == "cd":
        var p = "."
        if len(args) > 0:
            p = args[0]
        bad = p
        r = resolve(nodes, p, cwd)
        err = r[1]
        if err == "":
            t = r[0]
            if cmd == "cat":
                if nodes[t].dir:
                    err = "Is a directory"
                else:
                    print(nodes[t].content)
            elif cmd == "cd":
                if nodes[t].dir:
                    cwd = t
                else:
                    err = "Not a directory"
            else:
                if nodes[t].dir:
                    for nm in sorted(nodes[t].kids.keys()):
                        if nodes[nodes[t].kids[nm]].dir:
                            print(nm + "/")
                        else:
                            print(nm)
                else:
                    print(nodes[t].name)
    elif cmd == "rm" or cmd == "rmdir":
        r = resolve(nodes, args[0], cwd)
        err = r[1]
        if err == "":
            t = r[0]
            if cmd == "rmdir" and not nodes[t].dir:
                err = "Not a directory"
            elif is_busy(nodes, t, cwd):
                err = "Device or resource busy"
            elif cmd == "rm" and nodes[t].dir and flag == "":
                err = "Is a directory"
            elif cmd == "rmdir" and len(nodes[t].kids) > 0:
                err = "Directory not empty"
            else:
                nodes[nodes[t].parent].kids.remove(nodes[t].name)
    else:
        ismv = cmd == "mv"
        r = resolve(nodes, args[0], cwd)
        err = r[1]
        if err == "":
            s = r[0]
            if ismv and is_busy(nodes, s, cwd):
                err = "Device or resource busy"
            elif (not ismv) and nodes[s].dir and flag == "":
                err = "Is a directory"
            if err == "":
                bad = args[1]
                c = creating(nodes, args[1], cwd)
                err = c[3]
                if err == "":
                    var dpar = c[0]
                    var dname = c[1]
                    if c[2] >= 0 and nodes[c[2]].dir:
                        dpar = c[2]
                        dname = nodes[s].name
                    dest = nodes[dpar].kids.get(dname).unwrap_or(-1)
                    if s != 0 and dest == s:
                        err = "Invalid argument"
                    if err == "" and nodes[s].dir:
                        var cur = dpar
                        while true:
                            if cur == s:
                                err = "Invalid argument"
                                break
                            if cur == 0:
                                break
                            cur = nodes[cur].parent
                    if err == "" and dest >= 0:
                        dd = nodes[dest].dir
                        if nodes[s].dir and dd:
                            err = "File exists"
                        elif nodes[s].dir:
                            err = "Not a directory"
                        elif dd:
                            err = "Is a directory"
                    if err == "":
                        if ismv:
                            nodes[nodes[s].parent].kids.remove(nodes[s].name)
                            nodes[s].name = dname
                            nodes[s].parent = dpar
                            nodes[dpar].kids.set(dname, s)
                        else:
                            copy_node(nodes, s, dpar, dname)
        else:
            bad = args[0]
    if err != "":
        print(f"line {n}: {cmd}: {bad}: {err}")
        return false
    return true

def main() throws IoError:
    """Read commands from stdin and run them.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var nodes = [Node(true, "", 0, "", {})]
    var cwd = 0
    var failed = false
    for i, line in enumerate(lines, 1):
        toks = [w for w in line.split(" ") if w != ""]
        if len(toks) == 0:
            continue
        if not run(nodes, cwd, toks, i):
            failed = true
    if failed:
        exit(1)
