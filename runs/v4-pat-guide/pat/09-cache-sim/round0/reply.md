```pat
"""Size-aware cache simulator with LRU, LFU and FIFO eviction."""

class Cache:
    """The cache state.

    policy: LRU, LFU or FIFO.
    cap: capacity in bytes.
    keys: entry keys.
    sizes: entry sizes.
    ins: inserted line numbers.
    last: last use line numbers.
    uses: use counts.
    hits: GET hits.
    misses: GET misses.
    evictions: evictions so far.
    """
    policy: str
    cap: int
    keys: list[str]
    sizes: list[int]
    ins: list[int]
    last: list[int]
    uses: list[int]
    hits: int
    misses: int
    evictions: int

    def find(self, key: str) -> int:
        """Find an entry.

        key: the key.
        returns: its index or -1.
        """
        for i in range(len(self.keys)):
            if self.keys[i] == key:
                return i
        return -1

    def remove_at(var self, i: int):
        """Remove the entry at an index.

        i: the index.
        """
        var nk: list[str] = []
        var ns: list[int] = []
        var ni: list[int] = []
        var nl: list[int] = []
        var nu: list[int] = []
        for j in range(len(self.keys)):
            if j != i:
                nk.append(self.keys[j])
                ns.append(self.sizes[j])
                ni.append(self.ins[j])
                nl.append(self.last[j])
                nu.append(self.uses[j])
        self.keys = move nk
        self.sizes = move ns
        self.ins = move ni
        self.last = move nl
        self.uses = move nu

    def less(self, a: int, b: int) -> bool:
        """Eviction order comparison.

        a: first index.
        b: second index.
        returns: true if a is evicted before b.
        """
        if self.policy == "LRU":
            return self.last[a] < self.last[b]
        if self.policy == "FIFO":
            return self.ins[a] < self.ins[b]
        if self.uses[a] != self.uses[b]:
            return self.uses[a] < self.uses[b]
        return self.last[a] < self.last[b]

    def victim(self, skip: str) -> int:
        """The next entry to evict.

        skip: a key never chosen.
        returns: its index or -1.
        """
        var best = -1
        for i in range(len(self.keys)):
            if self.keys[i] == skip:
                continue
            if best < 0 or self.less(i, best):
                best = i
        return best

    def used(self) -> int:
        """Used bytes.

        returns: the sum of sizes.
        """
        var t = 0
        for s in self.sizes:
            t += s
        return t

    def shrink(var self, skip: str):
        """Evict while over capacity.

        skip: a key that is protected.
        """
        while self.used() > self.cap:
            v = self.victim(skip)
            if v < 0:
                break
            print(f"evict {self.keys[v]}")
            self.remove_at(v)
            self.evictions += 1

def parse_num(s: str) -> int:
    """Parse a 1 to 9 digit number.

    s: the token.
    returns: the value or -1.
    """
    if len(s) < 1 or len(s) > 9:
        return -1
    var v = 0
    for c in s:
        if c < '0' or c > '9':
            return -1
        v = v * 10 + int(c) - int('0')
    return v

def valid_key(s: str) -> bool:
    """Check a key.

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

def tokens(line: str) -> list[str]:
    """Split a line on spaces.

    line: the line.
    returns: the non-empty tokens.
    """
    return [w for w in line.split(" ") if w != ""]

def main() throws IoError:
    """Run the simulation.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) == 0:
        print("error: bad header")
        exit(2)
    h = tokens(lines[0])
    var cap0 = -1
    if len(h) == 3 and h[0] == "cache" and (h[1] == "LRU" or h[1] == "LFU" or h[1] == "FIFO"):
        cap0 = parse_num(h[2])
    if cap0 < 1:
        print("error: bad header")
        exit(2)
    var ks: list[str] = []
    var ss: list[int] = []
    var ii: list[int] = []
    var ll: list[int] = []
    var uu: list[int] = []
    var c = Cache(h[1], cap0, move ks, move ss, move ii, move ll, move uu, 0, 0, 0)
    var bad = false
    for li in range(1, len(lines)):
        n = li + 1
        t = tokens(lines[li])
        if len(t) == 0:
            continue
        cmd = t[0]
        var ok = false
        if cmd == "GET" and len(t) == 2 and valid_key(t[1]):
            ok = true
            i = c.find(t[1])
            if i >= 0:
                c.uses[i] += 1
                c.last[i] = n
                c.hits += 1
                print(f"hit {t[1]}")
            else:
                c.misses += 1
                print(f"miss {t[1]}")
        elif cmd == "PUT" and len(t) == 3 and valid_key(t[1]) and parse_num(t[2]) >= 1:
            ok = true
            key = t[1]
            size = parse_num(t[2])
            i = c.find(key)
            if size > c.cap:
                print(f"reject {key}")
                if i >= 0:
                    c.remove_at(i)
            elif i >= 0:
                c.sizes[i] = size
                c.uses[i] += 1
                c.last[i] = n
                c.shrink(key)
                print(f"updated {key}")
            else:
                c.keys.append(key)
                c.sizes.append(size)
                c.ins.append(n)
                c.last.append(n)
                c.uses.append(1)
                c.shrink(key)
                print(f"stored {key}")
        elif cmd == "DEL" and len(t) == 2 and valid_key(t[1]):
            ok = true
            i = c.find(t[1])
            if i >= 0:
                c.remove_at(i)
                print(f"deleted {t[1]}")
            else:
                print(f"absent {t[1]}")
        elif cmd == "RESIZE" and len(t) == 2 and parse_num(t[1]) >= 1:
            ok = true
            c.cap = parse_num(t[1])
            c.shrink("")
            print(f"capacity {c.cap}")
        elif cmd == "STATS" and len(t) == 1:
            ok = true
            print(f"stats hits {c.hits} misses {c.misses} evictions {c.evictions} items {len(c.keys)} bytes {c.used()}")
        if not ok:
            bad = true
            print(f"line {n}: bad command")
    print("---")
    print(f"hits {c.hits}")
    print(f"misses {c.misses}")
    print(f"evictions {c.evictions}")
    print(f"bytes {c.used()} of {c.cap}")
    total = c.hits + c.misses
    if total == 0:
        print("hit ratio -")
    else:
        num = c.hits * 10000
        q = (num * 2 + total) / (2 * total)
        whole = q / 100
        frac = q % 100
        print(f"hit ratio {whole}.{frac:02d}%")
    while len(c.keys) > 0:
        v = c.victim("")
        print(f"{c.keys[v]} {c.sizes[v]} {c.uses[v]}")
        c.remove_at(v)
    if bad:
        exit(1)
    exit(0)
```