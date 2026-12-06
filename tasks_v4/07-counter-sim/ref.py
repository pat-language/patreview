import re
import sys

ID = re.compile(r"[a-z0-9]+")
NUM = re.compile(r"[0-9]{1,9}")


class Customer:
    def __init__(self, t, cid, service, vip, patience):
        self.t, self.cid, self.service, self.vip, self.patience = t, cid, service, vip, patience
        self.deadline = t + patience


def parse(lines):
    """Return (counter kinds, customers) or exit 2 on the first invalid line."""
    def fail(no, msg):
        sys.stdout.write(f"error line {no}: {msg}\n")
        sys.exit(2)

    head = lines[0].split() if lines else []
    if len(head) != 2 or head[0] != "counters" or not re.fullmatch(r"[RV]+", head[1]):
        fail(1, "bad header")
    kinds = head[1]
    customers, seen = [], set()
    for no, line in enumerate(lines[1:], 2):
        toks = line.split()
        ok = (len(toks) == 5 and NUM.fullmatch(toks[0]) and ID.fullmatch(toks[1])
              and NUM.fullmatch(toks[2]) and int(toks[2]) > 0 and toks[3] in ("vip", "reg")
              and NUM.fullmatch(toks[4]) and int(toks[4]) > 0)
        if not ok:
            fail(no, "bad fields")
        if toks[1] in seen:
            fail(no, f"duplicate id {toks[1]}")
        t = int(toks[0])
        if customers and t < customers[-1].t:
            fail(no, "unsorted arrival")
        seen.add(toks[1])
        customers.append(Customer(t, toks[1], int(toks[2]), toks[3] == "vip", int(toks[4])))
    return kinds, customers


def fmt_mean(total, n):
    q = (200 * total + n) // (2 * n)
    return f"{q // 100}.{q % 100:02d}"


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    kinds, customers = parse(lines)
    k = len(kinds)
    current = [None] * k        # customer in service at each counter
    ends = [0] * k              # departure time of that customer
    served = [0] * k
    busy = [0] * k
    waiting = []                # waiting customers in arrival order
    log = []
    nserved = nabandoned = total_wait = max_queue = 0
    nxt = 0
    end = 0
    while True:
        cands = [ends[c] for c in range(k) if current[c] is not None]
        cands += [w.deadline for w in waiting]
        if nxt < len(customers):
            cands.append(customers[nxt].t)
        if not cands:
            break
        t = min(cands)
        end = t
        for c in range(k):
            if current[c] is not None and ends[c] == t:
                log.append(f"{t} depart {current[c].cid} {c + 1}")
                current[c] = None
        still = []
        for w in waiting:
            if w.deadline == t:
                log.append(f"{t} abandon {w.cid}")
                nabandoned += 1
            else:
                still.append(w)
        waiting = still
        while nxt < len(customers) and customers[nxt].t == t:
            log.append(f"{t} arrive {customers[nxt].cid}")
            waiting.append(customers[nxt])
            nxt += 1
        order = [w for w in waiting if w.vip] + [w for w in waiting if not w.vip]
        started = set()
        for w in order:
            free = [c for c in range(k) if current[c] is None]
            choice = None
            if w.vip:
                choice = next((c for c in free if kinds[c] == "V"), None)
            if choice is None:
                choice = next((c for c in free if kinds[c] == "R"), None)
            if choice is None:
                continue
            current[choice] = w
            ends[choice] = t + w.service
            served[choice] += 1
            busy[choice] += w.service
            nserved += 1
            total_wait += t - w.t
            started.add(w.cid)
            log.append(f"{t} start {w.cid} {choice + 1}")
        waiting = [w for w in waiting if w.cid not in started]
        max_queue = max(max_queue, len(waiting))
    out = log
    out.append(f"served {nserved}")
    out.append(f"abandoned {nabandoned}")
    out.append(f"mean wait {fmt_mean(total_wait, nserved) if nserved else '-'}")
    out.append(f"max queue {max_queue}")
    out.append(f"end {end}")
    for c in range(k):
        out.append(f"counter {c + 1} {kinds[c]} served {served[c]} busy {busy[c]}")
    sys.stdout.write("".join(l + "\n" for l in out))


main()
