```pat
"""Simulate a size-aware cache under LRU, LFU or FIFO eviction."""

class Entry:
    """One cached entry.

    key: its key.
    size: its size in bytes.
    inserted: line number of the PUT that created it.
    last: line number of its last use.
    uses: how many times it was used.
    """
    key: str
    size: int
    inserted: int
    last: int
    uses: int

class Cache:
    """The cache state.

    policy: 0 LRU, 1 LFU, 2 FIFO.
    capacity: the capacity in bytes.
    entries: the entries, in no particular order.
    hits: GET hits.
    misses: GET misses.
    evictions: evictions so far.
    """
    policy: int
    capacity: int
    entries: list[Entry]
    hits: int
    misses: int
    evictions: int

    def find(self, key: str) -> int:
        """Find an entry.

        key: the key.
        returns: its index, or -1.
        """
        for i in range(len(self.entries)):
            if self.entries[i].key == key:
                return i
        return -1

    def used(self) -> int:
        """The used bytes.

        returns: the sum of the sizes.
        """
        var t = 0
        for e in self.entries:
            t += e.size
        return t

    def remove_at(var self, i: int):
        """Remove the entry at an index.

        i: the index.
        """
        last_i = len(self.entries) - 1
        self.entries.swap(i, last_i)
        gone = self.entries.pop()

    def evict_one(var self, skip: str) -> bool:
        """Evict the first-ranked entry other than skip.

        skip: the key that must stay.
        returns: false when there was nothing to evict.
        """
        var v = -1
        for i in range(len(self.entries)):
            if self.entries[i].key == skip:
                continue
            if v == -1 or less(self.entries[i], self.entries[v], self.policy):
                v = i
        if v == -1:
            return false
        k = self.entries[v].key
        print(f"evict {k}")
        self.remove_at(v)
        self.evictions += 1
        return true

    def evict_while(var self, skip: str):
        """Evict while used bytes exceed the capacity.

        skip: the key that must stay.
        """
        while self.used() > self.capacity:
            if not self.evict_one(skip):
                break

    def sort_entries(var self):
        """Order the entries by eviction order."""
        n = len(self.entries)
        for i in range(n):
            var m = i
            for j in range(i + 1, n):
                if less(self.entries[j], self.entries[m], self.policy):
                    m = j
            self.entries.swap(i, m)

def less(a: Entry, b: Entry, p: int) -> bool:
    """Whether a is evicted before b.

    a: one entry.
    b: another entry.
    p: the policy.
    returns: true when a ranks first.
    """
    if p == 0:
        return a.last < b.last
    if p == 1:
        if a.uses != b.uses:
            return a.uses < b.uses
        return a.last < b.last
    return a.inserted < b.inserted

def tokens(line: str) -> list[str]:
    """Split a line on spaces.

    line: the text.
    returns: the non-empty tokens.
    """
    return [w for w in line.split(" ") if w != ""]

def is_key(s: str) -> bool:
    """Check a key.

    s: the token.
    returns: true when valid.
    """
    if len(s) == 0:
        return false
    for c in s:
        ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if not ok:
            return false
    return true

def parse_pos(s: str) -> int:
    """Parse a number of 1 to 9 digits that is at least 1.

    s: the token.
    returns: the value, or -1 when invalid or zero.
    """
    if len(s) == 0 or len(s) > 9:
        return -1
    var v = 0
    for c in s:
        if c < '0' or c > '9':
            return -1
        v = v * 10 + (int(c) - 48)
    if v < 1:
        return -1
    return v

def handle(cache: var Cache, t: list[str], n: int) -> bool:
    """Run one command.

    cache: the cache, changed in place.
    t: the tokens.
    n: the line number.
    returns: false when the command is bad.
    """
    cmd = t[0]
    if cmd == "GET" and len(t) == 2 and is_key(t[1]):
        i = cache.find(t[1])
        if i >= 0:
            cache.entries[i].uses += 1
            cache.entries[i].last = n
            cache.hits += 1
            print(f"hit {t[1]}")
        else:
            cache.misses += 1
            print(f"miss {t[1]}")
        return true
    if cmd == "DEL" and len(t) == 2 and is_key(t[1]):
        i = cache.find(t[1])
        if i >= 0:
            cache.remove_at(i)
            print(f"deleted {t[1]}")
        else:
            print(f"absent {t[1]}")
        return true
    if cmd == "RESIZE" and len(t) == 2:
        c = parse_pos(t[1])
        if c < 1:
            return false
        cache.capacity = c
        cache.evict_while("")
        print(f"capacity {c}")
        return true
    if cmd == "STATS" and len(t) == 1:
        h = cache.hits
        m = cache.misses
        e = cache.evictions
        items = len(cache.entries)
        b = cache.used()
        print(f"stats hits {h} misses {m} evictions {e} items {items} bytes {b}")
        return true
    if cmd == "PUT" and len(t) == 3 and is_key(t[1]):
        size = parse_pos(t[2])
        if size < 1:
            return false
        key = t[1]
        i = cache.find(key)
        if size > cache.capacity:
            print(f"reject {key}")
            if i >= 0:
                cache.remove_at(i)
            return true
        if i >= 0:
            cache.entries[i].size = size
            cache.entries[i].uses += 1
            cache.entries[i].last = n
            cache.evict_while(key)
            print(f"updated {key}")
        else:
            cache.entries.append(Entry(key, size, n, n, 1))
            cache.evict_while(key)
            print(f"stored {key}")
        return true
    return false

def main() throws IoError:
    """Read the commands from stdin and simulate the cache.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var policy = -1
    var cap = -1
    if len(lines) > 0:
        h = tokens(lines[0])
        if len(h) == 3 and h[0] == "cache":
            if h[1] == "LRU":
                policy = 0
            elif h[1] == "LFU":
                policy = 1
            elif h[1] == "FIFO":
                policy = 2
            cap = parse_pos(h[2])
    if policy < 0 or cap < 1:
        print("error: bad header")
        exit(2)
    var cache = Cache(policy, cap, [], 0, 0, 0)
    var bad = 0
    for i in range(1, len(lines)):
        t = tokens(lines[i])
        if len(t) == 0:
            continue
        n = i + 1
        if not handle(cache, t, n):
            print(f"line {n}: bad command")
            bad += 1
    print("---")
    hits = cache.hits
    misses = cache.misses
    ev = cache.evictions
    used = cache.used()
    capn = cache.capacity
    print(f"hits {hits}")
    print(f"misses {misses}")
    print(f"evictions {ev}")
    print(f"bytes {used} of {capn}")
    d = hits + misses
    if d == 0:
        print("hit ratio -")
    else:
        q = (2 * hits * 10000 + d) / (2 * d)
        whole = q / 100
        frac = q % 100
        print(f"hit ratio {whole}.{frac:02d}%")
    cache.sort_entries()
    for e in cache.entries:
        print(f"{e.key} {e.size} {e.uses}")
    if bad > 0:
        exit(1)
```