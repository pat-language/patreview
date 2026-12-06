```pat
"""Lexicographically smallest topological order."""

extern "C":
    fn exit(code: int)

def quit(code: int):
    """Exit the process with a code.

    code: the exit status.
    """
    unsafe:
        exit(code)

def push(h: var list[int], v: int):
    """Push onto a min-heap.

    h: the heap.
    v: the value.
    """
    h.append(v)
    var i = len(h) - 1
    while i > 0:
        var par = (i - 1) / 2
        if h[par] > h[i]:
            h.swap(par, i)
            i = par
        else:
            break

def pop_min(h: var list[int]) -> int:
    """Pop the smallest value of a min-heap.

    h: the heap, not empty.
    returns: the smallest value.
    """
    var top = h[0]
    var last = h.pop().unwrap()
    var n = len(h)
    if n > 0:
        h[0] = last
        var i = 0
        while true:
            var l = 2 * i + 1
            var r = l + 1
            var m = i
            if l < n and h[l] < h[m]:
                m = l
            if r < n and h[r] < h[m]:
                m = r
            if m == i:
                break
            h.swap(m, i)
            i = m
    return top

def main():
    """Read the graph and print the smallest topological order."""
    var text = read_file("/dev/stdin").unwrap()
    var lines = text.split("\n")
    var rows: list[list[str]] = []
    var seen: set[str] = set()
    var names: list[str] = []
    for i in range(len(lines)):
        var toks: list[str] = []
        for piece in lines[i].split(" "):
            if len(piece) > 0:
                toks.append(piece.clone())
        if len(toks) >= 3:
            print(f"invalid line {i + 1}")
            quit(2)
        for t in toks:
            if not seen.contains(t):
                seen.add(t.clone())
                names.append(t.clone())
        if len(toks) > 0:
            rows.append(move toks)
    var sn = sorted(names)
    var rank: dict[str, int] = {}
    for i, s in enumerate(sn):
        rank.set(s.clone(), i)
    var n = len(sn)
    var adj: list[list[int]] = []
    var indeg: list[int] = []
    for k in range(n):
        adj.append([])
        indeg.append(0)
    for row in rows:
        if len(row) == 2:
            var a = rank[row[0]]
            var b = rank[row[1]]
            adj[a].append(b)
            indeg[b] += 1
    var heap: list[int] = []
    for k in range(n):
        if indeg[k] == 0:
            push(heap, k)
    var out: list[int] = []
    while len(heap) > 0:
        var u = pop_min(heap)
        out.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                push(heap, v)
    if len(out) < n:
        print("cycle")
        quit(1)
    for u in out:
        print(sn[u])
```