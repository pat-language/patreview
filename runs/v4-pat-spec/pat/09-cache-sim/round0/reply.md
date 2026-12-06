```pat
"""Size-aware cache simulator."""

class Cache:
    """A byte-capacity cache with an eviction policy.

    policy: LRU, LFU or FIFO.
    cap: the capacity in bytes.
    hits: GET hits.
    misses: GET misses.
    evs: evictions.
    used: used bytes.
    size: entry sizes.
    ins: inserted line numbers.
    last: last use line numbers.
    uses: use counts.
    """
    policy: str
    cap: int
    hits: int
    misses: int
    evs: int
    used: int
    size: dict[str, int]
    ins: dict[str, int]
    last: dict[str, int]
    uses: dict[str, int]

    def rank(self, k: str) -> tuple[int, int]:
        """The eviction rank of an entry.

        k: the key.
        returns: a tuple, smaller is evicted first.
        """
        if self.policy == "LRU":
            return (self.last[k], 0)
        if self.policy == "LFU":
            return (self.uses[k], self.last[k])
        return (self.ins[k], 0)

    def drop_key(var self, k: str):
        """Remove an entry, fixing the used bytes.

        k: the key, present.
        """
        self.used -= self.size[k]
        self.size.remove(k)
        self.ins.remove(k)
        self.last.remove(k)
        self.uses.remove(k)

    def evict_one(var self, skip: str) -> bool:
        """Evict the first ranked entry other than skip.

        skip: the key never evicted.
        returns: true if an entry was evicted.
        """
        var best = ""
        var br = (0, 0)
        var found = false
        for k in self.size.keys():
            if k == skip:
                continue
            r = self.rank(k)
            if not found or r < br:
                best = k
                br = r
                found = true
        if not found:
            return false
        self.drop_key(best)
        self.evs += 1
        print(f"evict {best}")
        return true

    def touch(var self, k: str, n: int):
        """Record a use.

        k: the key, present.
        n: the line number.
        """
        self.uses.set(k, self.uses[k] + 1)
        self.last.set(k, n)

    def put(var self, k: str, sz: int, n: int):
        """Run a PUT.

        k: the key.
        sz: the size.
        n: the line number.
        """
        if sz > self.cap:
            print(f"reject {k}")
            if self.size.contains(k):
                self.drop_key(k)
            return
        var msg = "stored"
        if self.size.contains(k):
            self.used += sz - self.size[k]
            self.size.set(k, sz)
            self.touch(k, n)
            msg = "updated"
        else:
            self.size.set(k, sz)
            self.ins.set(k, n)
            self.last.set(k, n)
            self.uses.set(k, 1)
            self.used += sz
        while self.used > self.cap:
            if not self.evict_one(k):
                break
        print(f"{msg} {k}")

    def cmd(var self, n: int, t: list[str]) -> bool:
        """Run one command.

        n: the line number.
        t: the tokens, non-empty.
        returns: false for a bad command.
        """
        c = t[0]
        if c == "GET" and len(t) == 2 and is_key(t[1]):
            k = t[1]
            if self.size.contains(k):
                self.touch(k, n)
                self.hits += 1
                print(f"hit {k}")
            else:
                self.misses += 1
                print(f"miss {k}")
            return true
        if c == "PUT" and len(t) == 3 and is_key(t[1]) and is_num(t[2]):
            sz = num(t[2])
            if sz >= 1:
                self.put(t[1], sz, n)
                return true
            return false
        if c == "DEL" and len(t) == 2 and is_key(t[1]):
            k = t[1]
            if self.size.contains(k):
                self.drop_key(k)
                print(f"deleted {k}")
            else:
                print(f"absent {k}")
            return true
        if c == "RESIZE" and len(t) == 2 and is_num(t[1]):
            v = num(t[1])
            if v >= 1:
                self.cap = v
                while self.used > self.cap:
                    if not self.evict_one(""):
                        break
                print(f"capacity {v}")
                return true
            return false
        if c == "STATS" and len(t) == 1:
            print(f"stats hits {self.hits} misses {self.misses} evictions {self.evs} items {len(self.size)} bytes {self.used}")
            return true
        return false

def is_key(s: str) -> bool:
    """Whether s is a valid key.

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

def is_num(s: str) -> bool:
    """Whether s is a number of 1 to 9 digits.

    s: the token.
    returns: true if valid.
    """
    if len(s) == 0 or len(s) > 9:
        return false
    for c in s:
        if c < '0' or c > '9':
            return false
    return true

def num(s: str) -> int:
    """The value of a valid number token.

    s: the digits.
    returns: the value.
    """
    var v = 0
    for c in s:
        v = v * 10 + (int(c) - 48)
    return v

def tokens(line: str) -> list[str]:
    """Split a line on spaces.

    line: the line.
    returns: the non-empty tokens.
    """
    return [t for t in line.split(" ") if t != ""]

def main() -> int:
    """Read the input, simulate, print the report.

    returns: the exit status.
    """
    text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    if len(lines) > 0 and lines[len(lines) - 1] == "":
        lines.pop()
    if len(lines) == 0:
        print("error: bad header")
        return 2
    h = tokens(lines[0])
    if len(h) != 3 or h[0] != "cache" or not (h[1] == "LRU" or h[1] == "LFU" or h[1] == "FIFO") or not is_num(h[2]) or num(h[2]) < 1:
        print("error: bad header")
        return 2
    var c = Cache(h[1], num(h[2]), 0, 0, 0, 0, {}, {}, {}, {})
    var bad = false
    for i in range(1, len(lines)):
        t = tokens(lines[i])
        if len(t) == 0:
            continue
        if not c.cmd(i + 1, t):
            print(f"line {i + 1}: bad command")
            bad = true
    print("---")
    print(f"hits {c.hits}")
    print(f"misses {c.misses}")
    print(f"evictions {c.evs}")
    print(f"bytes {c.used} of {c.cap}")
    d = c.hits + c.misses
    if d == 0:
        print("hit ratio -")
    else:
        q = (c.hits * 20000 + d) / (2 * d)
        print(f"hit ratio {q / 100}.{q % 100:02d}%")
    ks = sorted(c.size.keys(), key = lambda k: c.rank(k))
    for k in ks:
        print(f"{k} {c.size[k]} {c.uses[k]}")
    if bad:
        return 1
    return 0
```