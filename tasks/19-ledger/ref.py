import re
import sys

ACC = re.compile(r"[A-Za-z0-9_]+")
AMT = re.compile(r"([0-9]+)\.([0-9]{2})")
ARITY = {"open": 1, "deposit": 2, "withdraw": 2, "transfer": 3, "balance": 1}
NACC = {"open": 1, "deposit": 1, "withdraw": 1, "transfer": 2, "balance": 1}


def fmt(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    bal = {}
    out = []
    for no, line in enumerate(lines, 1):
        toks = [t for t in line.split(" ") if t]
        if not toks:
            continue
        cmd, args = toks[0], toks[1:]
        if cmd not in ARITY or len(args) != ARITY[cmd]:
            out.append(f"line {no}: bad command")
            continue
        accs = args[:NACC[cmd]]
        amt = None
        if len(args) > NACC[cmd]:
            m = AMT.fullmatch(args[-1])
            amt = int(m.group(1)) * 100 + int(m.group(2)) if m else 0
        if not all(ACC.fullmatch(a) for a in accs) or amt == 0:
            out.append(f"line {no}: bad command")
            continue
        if cmd == "open":
            if accs[0] in bal:
                out.append(f"line {no}: account exists {accs[0]}")
            else:
                bal[accs[0]] = 0
            continue
        missing = [a for a in accs if a not in bal]
        if missing:
            out.append(f"line {no}: unknown account {missing[0]}")
        elif cmd == "transfer" and accs[0] == accs[1]:
            out.append(f"line {no}: same account")
        elif cmd in ("withdraw", "transfer") and bal[accs[0]] < amt:
            out.append(f"line {no}: insufficient funds")
        elif cmd == "deposit":
            bal[accs[0]] += amt
        elif cmd == "withdraw":
            bal[accs[0]] -= amt
        elif cmd == "transfer":
            bal[accs[0]] -= amt
            bal[accs[1]] += amt
        else:
            out.append(f"{accs[0]} {fmt(bal[accs[0]])}")
    out.append("---")
    out += [f"{a} {fmt(bal[a])}" for a in sorted(bal)]
    sys.stdout.write("".join(l + "\n" for l in out))


main()
