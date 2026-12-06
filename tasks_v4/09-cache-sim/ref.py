import re
import sys

KEY = re.compile(r"[A-Za-z0-9_]+")
NUM = re.compile(r"[0-9]{1,9}")
POLICIES = ("LRU", "LFU", "FIFO")


class Entry:
    def __init__(self, size, line):
        self.size = size
        self.inserted = line
        self.last = line
        self.count = 1


def order_key(policy, key, e):
    if policy == "LRU":
        return e.last
    if policy == "LFU":
        return (e.count, e.last)
    return e.inserted


def percent(num, den):
    q = (20000 * num + den) // (2 * den)
    return f"{q // 100}.{q % 100:02d}%"


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    head = lines[0].split() if lines else []
    if (len(head) != 3 or head[0] != "cache" or head[1] not in POLICIES
            or not NUM.fullmatch(head[2]) or int(head[2]) == 0):
        sys.stdout.write("error: bad header\n")
        sys.exit(2)
    policy, cap = head[1], int(head[2])
    cache = {}
    used = hits = misses = evictions = 0
    bad = False
    out = []

    def victim(exclude):
        return min((k for k in cache if k != exclude), key=lambda k: order_key(policy, k, cache[k]))

    for no, line in enumerate(lines[1:], 2):
        toks = line.split()
        if not toks:
            continue
        cmd, args = toks[0], toks[1:]
        ok = ((cmd in ("GET", "DEL") and len(args) == 1 and KEY.fullmatch(args[0]))
              or (cmd == "PUT" and len(args) == 2 and KEY.fullmatch(args[0])
                  and NUM.fullmatch(args[1]) and int(args[1]) > 0)
              or (cmd == "RESIZE" and len(args) == 1 and NUM.fullmatch(args[0]) and int(args[0]) > 0)
              or (cmd == "STATS" and not args))
        if not ok:
            out.append(f"line {no}: bad command")
            bad = True
            continue
        if cmd == "STATS":
            out.append(f"stats hits {hits} misses {misses} evictions {evictions} "
                       f"items {len(cache)} bytes {used}")
            continue
        if cmd == "RESIZE":
            cap = int(args[0])
            while used > cap:
                v = victim(None)
                used -= cache.pop(v).size
                evictions += 1
                out.append(f"evict {v}")
            out.append(f"capacity {cap}")
            continue
        key = args[0]
        if cmd == "GET":
            if key in cache:
                hits += 1
                cache[key].last = no
                cache[key].count += 1
                out.append(f"hit {key}")
            else:
                misses += 1
                out.append(f"miss {key}")
        elif cmd == "DEL":
            if key in cache:
                used -= cache.pop(key).size
                out.append(f"deleted {key}")
            else:
                out.append(f"absent {key}")
        else:
            size = int(args[1])
            if size > cap:
                if key in cache:
                    used -= cache.pop(key).size
                out.append(f"reject {key}")
                continue
            if key in cache:
                e = cache[key]
                used += size - e.size
                e.size = size
                e.last = no
                e.count += 1
                verb = "updated"
            else:
                cache[key] = Entry(size, no)
                used += size
                verb = "stored"
            while used > cap:
                v = victim(key)
                used -= cache.pop(v).size
                evictions += 1
                out.append(f"evict {v}")
            out.append(f"{verb} {key}")
    out.append("---")
    out.append(f"hits {hits}")
    out.append(f"misses {misses}")
    out.append(f"evictions {evictions}")
    out.append(f"bytes {used} of {cap}")
    out.append(f"hit ratio {percent(hits, hits + misses) if hits + misses else '-'}")
    for k in sorted(cache, key=lambda k: order_key(policy, k, cache[k])):
        out.append(f"{k} {cache[k].size} {cache[k].count}")
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(1 if bad else 0)


main()
