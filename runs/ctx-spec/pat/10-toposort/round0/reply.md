```pat
"""Lexicographically smallest topological order."""


def push(h: var list[str], x: str):
    """Push onto a min-heap.

    h: the heap.
    x: the value.
    """
    h.append(x)
    var i = len(h) - 1
    while i > 0:
        p = (i - 1) / 2
        if h[i] < h[p]:
            h.swap(i, p)
            i = p
        else:
            break


def pop(h: var list[str]) -> str:
    """Pop the minimum of a non-empty min-heap.

    h: the heap.
    returns: the smallest value.
    """
    last = h.pop().unwrap()
    if len(h) == 0:
        return last
    top = h[0]
    h[0] = last
    var i = 0
    n = len(h)
    while true:
        l = 2 * i + 1
        r = l + 1
        var m = i
        if l < n and h[l] < h[m]:
            m = l
        if r < n and h[r] < h[m]:
            m = r
        if m == i:
            break
        h.swap(i, m)
        i = m
    return top


def node(index: var dict[str, int], names: var list[str], adj: var list[list[int]],
         indeg: var list[int], s: str) -> int:
    """Find or create a node.

    index: name to id.
    names: id to name.
    adj: adjacency lists.
    indeg: in-degrees.
    s: the name.
    returns: the node id.
    """
    if index.contains(s):
        return index[s]
    id = len(names)
    index.set(s, id)
    names.append(s)
    adj.append([])
    indeg.append(0)
    return id


def main():
    """Read the graph, print the smallest topological order."""
    text = read_file("/dev/stdin").unwrap_or("")
    var index: dict[str, int] = {}
    var names: list[str] = []
    var adj: list[list[int]] = []
    var indeg: list[int] = []
    var lineno = 0
    for line in text.split("\n"):
        lineno += 1
        var toks: list[str] = []
        for t in line.split(" "):
            if len(t) > 0:
                toks.append(t)
        if len(toks) >= 3:
            print(f"invalid line {lineno}")
            exit(2)
        if len(toks) == 1:
            node(index, names, adj, indeg, toks[0])
        elif len(toks) == 2:
            a = node(index, names, adj, indeg, toks[0])
            b = node(index, names, adj, indeg, toks[1])
            adj[a].append(b)
            indeg[b] += 1
    var heap: list[str] = []
    for i in range(len(names)):
        if indeg[i] == 0:
            push(heap, names[i])
    var order: list[str] = []
    while len(heap) > 0:
        s = pop(heap)
        order.append(s)
        u = index[s]
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                push(heap, names[v])
    if len(order) < len(names):
        print("cycle")
        exit(1)
    for s in order:
        print(s)
```