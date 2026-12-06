import re
import sys

INT = re.compile(r"-?[0-9]+")


class Error(Exception):
    pass


def tdiv(a, b):
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def evaluate(line):
    st = []

    def need(k):
        if len(st) < k:
            raise Error("stack underflow")

    for tok in line.split(" "):
        if tok == "":
            continue
        if INT.fullmatch(tok):
            st.append(int(tok))
        elif tok in ("+", "-", "*", "/", "%"):
            need(2)
            b = st.pop()
            a = st.pop()
            if tok == "+":
                st.append(a + b)
            elif tok == "-":
                st.append(a - b)
            elif tok == "*":
                st.append(a * b)
            else:
                if b == 0:
                    raise Error("division by zero")
                q = tdiv(a, b)
                st.append(q if tok == "/" else a - b * q)
        elif tok == "dup":
            need(1)
            st.append(st[-1])
        elif tok == "swap":
            need(2)
            st[-1], st[-2] = st[-2], st[-1]
        elif tok == "drop":
            need(1)
            st.pop()
        else:
            raise Error(f"bad token {tok}")
    if len(st) != 1:
        raise Error(f"stack has {len(st)} items")
    return str(st[0])


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    out = []
    failed = False
    for line in lines:
        try:
            out.append(evaluate(line))
        except Error as e:
            failed = True
            out.append(f"error: {e}")
    sys.stdout.write("".join(l + "\n" for l in out))
    sys.exit(1 if failed else 0)


main()
