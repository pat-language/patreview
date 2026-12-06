import os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(909)
BAD = ["get a", "GET", "GET a b", "PUT a", "PUT a 0", "PUT a -3", "PUT a 1x", "PUT a 1234567890",
       "PUT a-b 3", "DEL", "DEL a b", "RESIZE", "RESIZE 0", "RESIZE 5 6", "STATS 1", "stats",
       "PUT  a  3  4", "FLUSH", "GET a.b", "PUT a +4"]


def sp():
    return " " * rng.choice([1, 1, 1, 2])


def script(n, keys, cap, maxsize, bad_rate=0.0, resize_rate=0.0):
    out = []
    for _ in range(n):
        r = rng.random()
        k = rng.choice(keys)
        if r < bad_rate:
            out.append(rng.choice(BAD))
        elif r < bad_rate + resize_rate:
            cap = max(1, cap + rng.randint(-cap // 3, cap // 3))
            out.append(f"RESIZE{sp()}{cap}")
        elif r < 0.45:
            out.append(f"GET{sp()}{k}")
        elif r < 0.85:
            size = rng.randint(1, maxsize) if rng.random() > 0.02 else rng.randint(cap, 2 * cap)
            s = str(size) if rng.random() > 0.05 else "0" + str(size)
            out.append(f"PUT{sp()}{k}{sp()}{s}")
        elif r < 0.95:
            out.append(f"DEL{sp()}{k}")
        elif r < 0.98:
            out.append("STATS")
        else:
            out.append(rng.choice(["", "  "]))
    return out


def text(header, lines):
    return "".join(l + "\n" for l in [header] + lines)


lru_hand = ["PUT a 4", "PUT b 4", "GET a", "PUT c 4", "GET b", "PUT a 9", "GET a", "PUT a 3",
            "PUT b 2", "PUT B 2", "GET b", "PUT a 6", "PUT b 10", "GET b", "PUT b 5", "STATS",
            "DEL a", "DEL a", "GET B", "PUT b 11", "GET b", "STATS"]
lfu_hand = ["PUT a 3", "GET a", "GET a", "GET a", "PUT b 3", "PUT c 3", "GET c", "PUT b 6",
            "GET a", "PUT a 1", "PUT d 1", "GET d", "PUT e 2", "PUT d 3", "RESIZE 5", "PUT c 2",
            "GET c", "GET c", "PUT f 5", "STATS", "PUT g 1", "PUT h 1", "PUT i 1", "GET g",
            "PUT j 3", "RESIZE 010", "GET g", "GET g", "GET g", "PUT j 10", "GET i", "PUT j 11",
            "PUT g 4", "PUT G 5", "GET G"]

tests = [
    "",
    "cache LRU 0\nGET a\n",
    text("cache LRU 10", lru_hand),
    text("cache  LFU 007 ", lfu_hand),
    text("cache FIFO 20", script(150, list("abcdefgh") + ["A", "B_2"], 20, 8, 0.1, 0.03)),
    text("cache LRU 50", script(500, [f"k{i}" for i in range(25)], 50, 12, 0.02, 0.01)),
    text("cache LFU 64", script(2000, [f"k{i}" for i in range(40)], 64, 10, 0.01, 0.005)),
    text("cache LRU 1000", script(30000, [f"key{i}" for i in range(250)], 1000, 40, 0.005, 0.001)),
    text("cache LFU 500", script(30000, [f"x{i}" for i in range(300)], 500, 30, 0.005, 0.001)),
    text("cache FIFO 300", script(30000, [f"f{i}" for i in range(150)], 300, 25, 0.005, 0.004)),
]
emit(__file__, tests)
