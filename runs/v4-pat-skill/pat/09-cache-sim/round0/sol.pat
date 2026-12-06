"""Size-aware cache simulator with LRU, LFU and FIFO eviction."""

class Entry:
    """A cache entry.

    key: its key.
    size: its size in bytes.
    ins: line of creation.
    last: line of last use.
    uses: number of uses.
    """
    key: str
    size: int
    ins: int
    last: int
    uses: int

def valid_key(s: str) -> bool:
    """Tell whether s is a valid key.

    s: the token.
    returns: true if valid.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def num(s: str) -> int:
    """Parse a number of 1 to 9 digits.

    s: the token.
    returns: the value, or -1 if invalid.
    """
    if len(s) < 1 or len(s) > 9:
        return -1
    var v = 0
    for c in s:
        if c < '0' or c > '9':
            return -1
        v = v * 10 + (int(c) - 48)
    return v

def rank(e: Entry, pol: int) -> (int, int):
    """Eviction rank key of an entry.

    e: the entry.
    pol: 0 LRU, 1 LFU, 2 FIFO.
    returns: a sortable pair.
    """
    if pol == 0:
        return (e.last, 0)
    if pol == 1:
        return (e.uses, e.last)
    return (e.ins, 0)

def find(es: list[Entry], k: str) -> int:
    """Find an entry index.

    es: the entries.
    k: the key.
    returns: the index or -1.
    """
    for i in range(len(es)):
        if es[i].key == k:
            return i
    return -1

def remove_at(es: var list[Entry], i: int):
    """Remove entry i.

    es: the entries.
    i: the index.
    """
    es.swap(i, len(es) - 1)
    es.pop()

def used(es: list[Entry]) -> int:
    """Used bytes.

    es: the entries.
    returns: the sum of sizes.
    """
    var t = 0
    for e in es:
        t += e.size
    return t

def victim(es: list[Entry], pol: int, skip: str) -> int:
    """Index of the first-ranked entry other than skip.

    es: the entries.
    pol: the policy.
    skip: key to ignore.
    returns: the index, or -1.
    """
    var best = -1
    for i in range(len(es)):
        if es[i].key == skip:
            continue
        if best < 0 or rank(es[i], pol) < rank(es[best], pol):
            best = i
    return best

def main():
    """Read the commands and simulate."""
    text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    if len(lines) > 0 and lines[len(lines) - 1] == "":
        lines.pop()
    var hd: list[str] = []
    if len(lines) > 0:
        hd = [w for w in lines[0].split(" ") if w != ""]
    var pol = -1
    var cap = -1
    if len(hd) == 3 and hd[0] == "cache":
        if hd[1] == "LRU":
            pol = 0
        elif hd[1] == "LFU":
            pol = 1
        elif hd[1] == "FIFO":
            pol = 2
        cap = num(hd[2])
    if pol < 0 or cap < 1:
        print("error: bad header")
        exit(2)
    var es: list[Entry] = []
    var hits = 0
    var misses = 0
    var evs = 0
    var bad = false
    var out: list[str] = []
    for ln in range(2, len(lines) + 1):
        t = [w for w in lines[ln - 1].split(" ") if w != ""]
        if len(t) == 0:
            continue
        cmd = t[0]
        var ok = false
        if cmd == "GET" and len(t) == 2 and valid_key(t[1]):
            ok = true
            i = find(es, t[1])
            if i >= 0:
                hits += 1
                es[i].uses += 1
                es[i].last = ln
                out.append(f"hit {t[1]}")
            else:
                misses += 1
                out.append(f"miss {t[1]}")
        elif cmd == "DEL" and len(t) == 2 and valid_key(t[1]):
            ok = true
            i = find(es, t[1])
            if i >= 0:
                remove_at(es, i)
                out.append(f"deleted {t[1]}")
            else:
                out.append(f"absent {t[1]}")
        elif cmd == "STATS" and len(t) == 1:
            ok = true
            out.append(f"stats hits {hits} misses {misses} evictions {evs} items {len(es)} bytes {used(es)}")
        elif cmd == "RESIZE" and len(t) == 2 and num(t[1]) >= 1:
            ok = true
            cap = num(t[1])
            var u = used(es)
            while u > cap:
                v = victim(es, pol, "")
                u -= es[v].size
                out.append(f"evict {es[v].key}")
                remove_at(es, v)
                evs += 1
            out.append(f"capacity {cap}")
        elif cmd == "PUT" and len(t) == 3 and valid_key(t[1]) and num(t[2]) >= 1:
            ok = true
            k = t[1]
            sz = num(t[2])
            i = find(es, k)
            if sz > cap:
                out.append(f"reject {k}")
                if i >= 0:
                    remove_at(es, i)
            else:
                var final = ""
                if i >= 0:
                    es[i].size = sz
                    es[i].uses += 1
                    es[i].last = ln
                    final = f"updated {k}"
                else:
                    es.append(Entry(k, sz, ln, ln, 1))
                    final = f"stored {k}"
                var u = used(es)
                while u > cap:
                    v = victim(es, pol, k)
                    u -= es[v].size
                    out.append(f"evict {es[v].key}")
                    remove_at(es, v)
                    evs += 1
                out.append(final)
        if not ok:
            bad = true
            out.append(f"line {ln}: bad command")
    for o in out:
        print(o)
    print("---")
    print(f"hits {hits}")
    print(f"misses {misses}")
    print(f"evictions {evs}")
    print(f"bytes {used(es)} of {cap}")
    if hits + misses == 0:
        print("hit ratio -")
    else:
        d = hits + misses
        v = (hits * 20000 + d) / (2 * d)
        print(f"hit ratio {v / 100}.{v % 100:02d}%")
    order = sorted(range(len(es)), key = lambda i: rank(es[i], pol))
    for i in order:
        print(f"{es[i].key} {es[i].size} {es[i].uses}")
    if bad:
        exit(1)
