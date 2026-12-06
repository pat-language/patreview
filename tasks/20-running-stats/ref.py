import re
import sys

KEY = re.compile(r"[A-Za-z0-9_]+")
VAL = re.compile(r"-?[0-9]{1,7}")


def stats_line(key, st):
    n, mean, m2 = st if st else (0, 0.0, 0.0)
    if n == 0:
        return f"{key}\t0\tNA\tNA"
    var = "NA" if n == 1 else f"{m2 / (n - 1):.4f}"
    return f"{key}\t{n}\t{mean:.4f}\t{var}"


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    st = {}
    out = []
    malformed = 0
    for no, line in enumerate(lines, 1):
        toks = [t for t in line.split(" ") if t]
        if not toks:
            continue
        if len(toks) == 2 and toks[0] == "?" and KEY.fullmatch(toks[1]):
            out.append(stats_line(toks[1], st.get(toks[1])))
        elif len(toks) == 2 and KEY.fullmatch(toks[0]) and VAL.fullmatch(toks[1]):
            # Welford's update
            x = int(toks[1])
            n, mean, m2 = st.get(toks[0], (0, 0.0, 0.0))
            n += 1
            d = x - mean
            mean += d / n
            m2 += d * (x - mean)
            st[toks[0]] = (n, mean, m2)
        else:
            malformed += 1
            print(f"line {no}: malformed: {line!r}", file=sys.stderr)
    out.append("== final")
    out += [stats_line(k, st[k]) for k in sorted(st)]
    out.append(f"malformed {malformed}")
    sys.stdout.write("".join(l + "\n" for l in out))


main()
