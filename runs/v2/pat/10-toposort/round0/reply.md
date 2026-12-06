```pat
"""Lexicographically smallest topological order."""

def intern(name: str, ids: var dict[str, int], names: var list[str], adj: var list[list[int]], indeg: var list[int]) -> int:
    """Find or create the id of a node.

    name: the node name.
    ids: name to id map.
    names: id to name list.
    adj: adjacency lists.
    indeg: in-degrees.
    returns: the node id.
    """
    var o = ids.get(name)
    if o.is_some():
        return o.unwrap()
    id = len(names)
    ids.set(name, id)
    names.append(name)
    var empty: list[int] = []
    adj.append(move empty)
    indeg.append(0)
    return id

def push(h: var list[int], x: int, names: list[str]):
    """Push a node onto the min-heap ordered by name.

    h: the heap.
    x: the node id.
    names: id to name list.
    """
    h.append(x)
    var i = len(h) - 1
    while i > 0:
        p = (i - 1) / 2
        if names[h[i]] < names[h[p]]:
            h.swap(i, p)
            i = p
        else:
            break

def pop(h: var list[int], names: list[str]) -> int:
    """Pop the smallest node from the heap.

    h: the heap, non-empty.
    names: id to name list.
    returns: the node id with the smallest name.
    """
    top = h[0]
    last = h.pop().unwrap()
    if len(h) > 0:
        h[0] = last
        var i = 0
        n = len(h)
        while true:
            l = 2 * i + 1
            if l >= n:
                break
            var m = l
            r = l + 1
            if r < n and names[h[r]] < names[h[l]]:
                m = r
            if names[h[m]] < names[h[i]]:
                h.swap(i, m)
                i = m
            else:
                break
    return top

def main() -> int:
    """Read the graph and print the smallest topological order."""
    text = read_file("/dev/stdin").unwrap_or("")
    lines = text.split("\n")
    var ids: dict[str, int] = {}
    var names: list[str] = []
    var adj: list[list[int]] = []
    var indeg: list[int] = []
    for i in range(len(lines)):
        toks = [t for t in lines[i].split(" ") if len(t) > 0]
        n = len(toks)
        if n >= 3:
            print(f"invalid line {i + 1}")
            return 2
        if n == 1:
            intern(toks[0], ids, names, adj, indeg)
        elif n == 2:
            a = intern(toks[0], ids, names, adj, indeg)
            b = intern(toks[1], ids, names, adj, indeg)
            adj[a].append(b)
            indeg[b] += 1
    var h: list[int] = []
    total = len(names)
    for k in range(total):
        if indeg[k] == 0:
            push(h, k, names)
    var out: list[int] = []
    while len(h) > 0:
        x = pop(h, names)
        out.append(x)
        for j in adj[x]:
            indeg[j] -= 1
            if indeg[j] == 0:
                push(h, j, names)
    if len(out) < total:
        print("cycle")
        return 1
    for x in out:
        print(names[x])
    return 0
```