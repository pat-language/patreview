import sys
import re

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    num_re = re.compile(r'^[0-9]{1,9}$')
    key_re = re.compile(r'^[A-Za-z0-9_]+$')

    def bad_header():
        sys.stdout.write("error: bad header\n")
        sys.exit(2)

    if not lines:
        bad_header()
    h = [t for t in lines[0].split(' ') if t]
    if (len(h) != 3 or h[0] != 'cache' or h[1] not in ('LRU', 'LFU', 'FIFO')
            or not num_re.match(h[2]) or int(h[2]) < 1):
        bad_header()
    policy = h[1]
    cap = int(h[2])

    if policy == 'LRU':
        rank = lambda e: e[2]
    elif policy == 'LFU':
        rank = lambda e: (e[3], e[2])
    else:
        rank = lambda e: e[1]

    # entry: [size, inserted, last, uses]
    cache = {}
    out = []
    hits = misses = evictions = 0
    used = 0
    anybad = False

    def evict_while(exclude):
        nonlocal used, evictions
        while used > cap:
            best = None
            bk = None
            for k, e in cache.items():
                if k == exclude:
                    continue
                r = rank(e)
                if best is None or r < best:
                    best = r
                    bk = k
            if bk is None:
                break
            used -= cache[bk][0]
            del cache[bk]
            evictions += 1
            out.append("evict " + bk)

    for idx in range(1, len(lines)):
        n = idx + 1
        toks = [t for t in lines[idx].split(' ') if t]
        if not toks:
            continue
        cmd = toks[0]
        ok = False
        if cmd == 'GET' and len(toks) == 2 and key_re.match(toks[1]):
            ok = True
            k = toks[1]
            if k in cache:
                e = cache[k]
                e[2] = n
                e[3] += 1
                hits += 1
                out.append("hit " + k)
            else:
                misses += 1
                out.append("miss " + k)
        elif (cmd == 'PUT' and len(toks) == 3 and key_re.match(toks[1])
              and num_re.match(toks[2]) and int(toks[2]) >= 1):
            ok = True
            k = toks[1]
            size = int(toks[2])
            if size > cap:
                out.append("reject " + k)
                if k in cache:
                    used -= cache[k][0]
                    del cache[k]
            else:
                if k in cache:
                    e = cache[k]
                    used += size - e[0]
                    e[0] = size
                    e[1] = n
                    e[2] = n
                    e[3] += 1
                    final = "updated " + k
                else:
                    cache[k] = [size, n, n, 1]
                    used += size
                    final = "stored " + k
                evict_while(k)
                out.append(final)
        elif cmd == 'DEL' and len(toks) == 2 and key_re.match(toks[1]):
            ok = True
            k = toks[1]
            if k in cache:
                used -= cache[k][0]
                del cache[k]
                out.append("deleted " + k)
            else:
                out.append("absent " + k)
        elif (cmd == 'RESIZE' and len(toks) == 2 and num_re.match(toks[1])
              and int(toks[1]) >= 1):
            ok = True
            cap = int(toks[1])
            evict_while(None)
            out.append("capacity %d" % cap)
        elif cmd == 'STATS' and len(toks) == 1:
            ok = True
            out.append("stats hits %d misses %d evictions %d items %d bytes %d"
                       % (hits, misses, evictions, len(cache), used))
        if not ok:
            anybad = True
            out.append("line %d: bad command" % n)

    out.append("---")
    out.append("hits %d" % hits)
    out.append("misses %d" % misses)
    out.append("evictions %d" % evictions)
    out.append("bytes %d of %d" % (used, cap))
    t = hits + misses
    if t == 0:
        out.append("hit ratio -")
    else:
        q = (hits * 20000 + t) // (2 * t)
        out.append("hit ratio %d.%02d%%" % (q // 100, q % 100))
    for k, e in sorted(cache.items(), key=lambda kv: rank(kv[1])):
        out.append("%s %d %d" % (k, e[0], e[3]))
    sys.stdout.write("\n".join(out) + "\n")
    sys.exit(1 if anybad else 0)

main()
