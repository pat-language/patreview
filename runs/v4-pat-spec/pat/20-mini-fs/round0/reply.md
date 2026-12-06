```pat
"""In-memory file system shell."""

var KIND: list[int] = [0]
var PAR: list[int] = [0]
var NAME: list[str] = [""]
var CONT: list[str] = [""]
var KIDS: list[dict[str, int]] = []
var CWD = 0
var FAILED = false
var CT = -1
var CP = 0
var CN = ""

def emsg(code: int) -> str:
    """The message of an error code.

    code: the code.
    returns: the message.
    """
    if code == -1:
        return "No such file or directory"
    if code == -2:
        return "Not a directory"
    if code == 1:
        return "File exists"
    if code == 2:
        return "Is a directory"
    if code == 3:
        return "Device or resource busy"
    if code == 4:
        return "Directory not empty"
    return "Invalid argument"

def fail(n: int, cmd: str, path: str, code: int):
    """Report a failed command.

    n: the line number.
    cmd: the command word.
    path: the path reported.
    code: the error code.
    """
    FAILED = true
    print(f"line {n}: {cmd}: {path}: {emsg(code)}")

def valid(s: str) -> bool:
    """Tell whether a token is a valid path.

    s: the token.
    returns: true when valid.
    """
    if len(s) == 0:
        return false
    for c in s:
        var ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9')
        if c == '.' or c == '_' or c == '-' or c == '/':
            ok = true
        if not ok:
            return false
    return s[0] != '-'

def comps(p: str) -> list[str]:
    """The components of a path.

    p: the path.
    returns: its non-empty pieces.
    """
    var out: list[str] = []
    for piece in p.split("/"):
        if piece != "":
            out.append(piece)
    return out

def start(p: str) -> int:
    """The starting directory of a path.

    p: the path.
    returns: the root or the working directory.
    """
    if p[0] == '/':
        return 0
    return CWD

def resolve(st: int, cs: list[str], n: int) -> int:
    """Resolve the first n components.

    st: the start node.
    cs: the components.
    n: how many to take.
    returns: the node, or a negative error code.
    """
    var cur = st
    for i in range(n):
        if KIND[cur] == 1:
            return -2
        let_c = cs[i]
        if let_c == ".":
            cur = cur
        elif let_c == "..":
            cur = PAR[cur]
        else:
            var e = KIDS[cur].get(let_c).unwrap_or(-1)
            if e < 0:
                return -1
            cur = e
    return cur

def creating(path: str) -> int:
    """The creating form; sets CP, CN, CT.

    path: the path.
    returns: 0 or a negative error code.
    """
    var cs = comps(path)
    var st = start(path)
    var n = len(cs)
    if n == 0:
        CT = st
        CP = st
        CN = ""
        return 0
    var p = resolve(st, cs, n - 1)
    if p < 0:
        return p
    if KIND[p] == 1:
        return -2
    var last = cs[n - 1]
    if last == "." or last == "..":
        var t = resolve(st, cs, n)
        if t < 0:
            return t
        CP = p
        CN = ""
        CT = t
        return 0
    CP = p
    CN = last
    CT = KIDS[p].get(last).unwrap_or(-1)
    return 0

def make(kind: int, parent: int, name: str, content: str) -> int:
    """Create a node and link it.

    kind: 0 directory, 1 file.
    parent: the parent directory.
    name: the entry name.
    content: the file content.
    returns: the new node id.
    """
    var id = len(KIND)
    KIND.append(kind)
    PAR.append(parent)
    NAME.append(name)
    CONT.append(content)
    var d: dict[str, int] = {}
    KIDS.append(move d)
    KIDS[parent].set(name, id)
    return id

def busy(t: int) -> bool:
    """Tell whether t is the working directory or an ancestor.

    t: the node.
    returns: true when busy.
    """
    var cur = CWD
    while true:
        if cur == t:
            return true
        if cur == 0:
            return false
        cur = PAR[cur]
    return false

def mkdir_p(path: str) -> int:
    """Run mkdir -p.

    path: the path.
    returns: 0 or an error code.
    """
    var cs = comps(path)
    var cur = start(path)
    for c in cs:
        if KIND[cur] == 1:
            return -2
        if c == ".":
            cur = cur
        elif c == "..":
            cur = PAR[cur]
        else:
            var e = KIDS[cur].get(c).unwrap_or(-1)
            if e < 0:
                cur = make(0, cur, c, "")
            else:
                cur = e
    if KIND[cur] == 1:
        return 1
    return 0

def copy_node(t: int, parent: int, name: str) -> int:
    """Copy a node recursively.

    t: the source node.
    parent: the destination directory.
    name: the new name.
    returns: the new node id.
    """
    var id = make(KIND[t], parent, name, CONT[t])
    if KIND[t] == 0:
        var ks = KIDS[t].keys()
        for k in ks:
            var c = KIDS[t].get(k).unwrap()
            copy_node(c, id, k)
    return id

def move_copy(n: int, cmd: str, a: list[str], rec: bool):
    """Run mv or cp.

    n: the line number.
    cmd: mv or cp.
    a: the two paths.
    rec: whether -r was given.
    """
    var src = a[0]
    var dst = a[1]
    var cs = comps(src)
    var t = resolve(start(src), cs, len(cs))
    if t < 0:
        fail(n, cmd, src, t)
        return
    if cmd == "mv":
        if busy(t):
            fail(n, cmd, src, 3)
            return
    elif KIND[t] == 0 and not rec:
        fail(n, cmd, src, 2)
        return
    var e = creating(dst)
    if e < 0:
        fail(n, cmd, dst, e)
        return
    var dp = CP
    var dn = CN
    if CT >= 0 and KIND[CT] == 0:
        dp = CT
        dn = NAME[t]
    if t == 0:
        fail(n, cmd, dst, 5)
        return
    var ex = KIDS[dp].get(dn).unwrap_or(-1)
    if ex == t:
        fail(n, cmd, dst, 5)
        return
    if KIND[t] == 0:
        var w = dp
        while true:
            if w == t:
                fail(n, cmd, dst, 5)
                return
            if w == 0:
                break
            w = PAR[w]
    if ex >= 0:
        if KIND[t] == 1:
            if KIND[ex] == 0:
                fail(n, cmd, dst, 2)
                return
        elif KIND[ex] == 1:
            fail(n, cmd, dst, -2)
            return
        else:
            fail(n, cmd, dst, 1)
            return
    if cmd == "mv":
        KIDS[PAR[t]].remove(NAME[t])
        PAR[t] = dp
        NAME[t] = dn
        KIDS[dp].set(dn, t)
    else:
        copy_node(t, dp, dn)

def tree(id: int, pad: str):
    """Print the entries below a directory.

    id: the directory.
    pad: the indentation.
    """
    var ks = sorted(KIDS[id].keys())
    for k in ks:
        var c = KIDS[id].get(k).unwrap()
        print(pad + k + ("/" if KIND[c] == 0 else ""))
        if KIND[c] == 0:
            tree(c, pad + "  ")

def arity_ok(cmd: str, a: list[str]) -> bool:
    """Check the arguments of a command.

    cmd: the command word.
    a: the arguments, flag removed.
    returns: true when well formed.
    """
    var k = len(a)
    if cmd == "write":
        return k >= 1 and valid(a[0])
    for x in a:
        if not valid(x):
            return false
    if cmd == "pwd" or cmd == "tree":
        return k == 0
    if cmd == "ls":
        return k <= 1
    if cmd == "mv" or cmd == "cp":
        return k == 2
    if cmd == "mkdir" or cmd == "touch" or cmd == "cat" or cmd == "cd" or cmd == "rm" or cmd == "rmdir":
        return k == 1
    return false

def run(n: int, line: str):
    """Run one input line.

    n: the line number.
    line: the text.
    """
    var toks: list[str] = []
    for t in line.split(" "):
        if t != "":
            toks.append(t)
    if len(toks) == 0:
        return
    var cmd = toks[0]
    var a = toks[1:]
    var flag = false
    if len(a) > 0:
        if (cmd == "mkdir" and a[0] == "-p") or ((cmd == "rm" or cmd == "cp") and a[0] == "-r"):
            flag = true
            a = a[1:]
    if not arity_ok(cmd, a):
        FAILED = true
        print(f"line {n}: bad command")
        return
    if cmd == "pwd":
        var parts: list[str] = []
        var cur = CWD
        while cur != 0:
            parts.append(NAME[cur])
            cur = PAR[cur]
        if len(parts) == 0:
            print("/")
        else:
            var s = ""
            for i in range(len(parts) - 1, -1, -1):
                s = s + "/" + parts[i]
            print(s)
        return
    if cmd == "tree":
        print("/")
        tree(0, "  ")
        return
    if cmd == "mv" or cmd == "cp":
        move_copy(n, cmd, a, flag)
        return
    var path = "."
    if len(a) > 0:
        path = a[0]
    if cmd == "mkdir":
        if flag:
            var r = mkdir_p(path)
            if r != 0:
                fail(n, cmd, path, r)
            return
        var e = creating(path)
        if e < 0:
            fail(n, cmd, path, e)
        elif CT >= 0:
            fail(n, cmd, path, 1)
        else:
            make(0, CP, CN, "")
        return
    if cmd == "touch":
        var e = creating(path)
        if e < 0:
            fail(n, cmd, path, e)
        elif CT < 0:
            make(1, CP, CN, "")
        return
    if cmd == "write":
        var e = creating(path)
        if e < 0:
            fail(n, cmd, path, e)
            return
        var content = " ".join(a[1:])
        if CT >= 0:
            if KIND[CT] == 0:
                fail(n, cmd, path, 2)
            else:
                CONT[CT] = content
        else:
            make(1, CP, CN, content)
        return
    var cs = comps(path)
    var t = resolve(start(path), cs, len(cs))
    if t < 0:
        fail(n, cmd, path, t)
        return
    if cmd == "cat":
        if KIND[t] == 0:
            fail(n, cmd, path, 2)
        else:
            print(CONT[t])
    elif cmd == "ls":
        if KIND[t] == 1:
            print(NAME[t])
        else:
            var ks = sorted(KIDS[t].keys())
            for k in ks:
                var c = KIDS[t].get(k).unwrap()
                print(k + ("/" if KIND[c] == 0 else ""))
    elif cmd == "cd":
        if KIND[t] == 1:
            fail(n, cmd, path, -2)
        else:
            CWD = t
    elif cmd == "rm":
        if busy(t):
            fail(n, cmd, path, 3)
        elif KIND[t] == 0 and not flag:
            fail(n, cmd, path, 2)
        else:
            KIDS[PAR[t]].remove(NAME[t])
    elif cmd == "rmdir":
        if KIND[t] == 1:
            fail(n, cmd, path, -2)
        elif busy(t):
            fail(n, cmd, path, 3)
        elif len(KIDS[t]) > 0:
            fail(n, cmd, path, 4)
        else:
            KIDS[PAR[t]].remove(NAME[t])

def main() -> int:
    """Read commands from stdin and run them.

    returns: 1 if any command failed, else 0.
    """
    var d: dict[str, int] = {}
    KIDS.append(move d)
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    for i in range(len(lines)):
        run(i + 1, lines[i])
    if FAILED:
        return 1
    return 0
```