import re
import sys

NUM = re.compile(r"[0-9]+")


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    by_chrom = {}
    invalid = 0
    for no, line in enumerate(lines, 1):
        if line == "" or line.startswith("#"):
            continue
        f = line.split("\t")
        ok = (len(f) == 3 and f[0] != "" and " " not in f[0]
              and NUM.fullmatch(f[1]) and NUM.fullmatch(f[2]) and int(f[1]) <= int(f[2]))
        if not ok:
            invalid += 1
            print(f"line {no}: invalid", file=sys.stderr)
            continue
        by_chrom.setdefault(f[0], []).append((int(f[1]), int(f[2])))
    out = []
    for chrom in sorted(by_chrom):
        ivs = sorted(by_chrom[chrom])
        cs, ce, n = ivs[0][0], ivs[0][1], 1
        for s, e in ivs[1:]:
            if s <= ce:
                ce = max(ce, e)
                n += 1
            else:
                out.append(f"{chrom}\t{cs}\t{ce}\t{n}\n")
                cs, ce, n = s, e, 1
        out.append(f"{chrom}\t{cs}\t{ce}\t{n}\n")
    out.append(f"invalid {invalid}\n")
    sys.stdout.write("".join(out))


main()
