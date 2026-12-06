```pat
"""Parse Newick trees from stdin, one per line, and print their statistics."""

class State:
    """Parser state and running statistics.

    pos: the current index in the line.
    leaves: leaves seen.
    internal: internal nodes seen.
    maxdepth: the deepest leaf.
    thousandths: sum of branch lengths in thousandths.
    """
    pos: int = 0
    leaves: int = 0
    internal: int = 0
    maxdepth: int = 0
    thousandths: int = 0

def is_digit(c: char) -> bool:
    """Whether a char is a decimal digit.

    c: the char.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def is_name(c: char) -> bool:
    """Whether a char may appear in a name.

    c: the char.
    returns: true for letters, digits and underscore.
    """
    return is_digit(c) or (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or c == '_'

def parse_tail(s: list[char], st: var State) -> bool:
    """Parse a name and an optional length.

    s: the line's chars.
    st: the state, advanced.
    returns: false when the length is malformed.
    """
    n = len(s)
    while st.pos < n and is_name(s[st.pos]):
        st.pos += 1
    if st.pos < n and s[st.pos] == ':':
        st.pos += 1
        var count = 0
        var whole = 0
        while st.pos < n and is_digit(s[st.pos]):
            whole = whole * 10 + (int(s[st.pos]) - 48)
            count += 1
            st.pos += 1
        if count == 0:
            return false
        var frac = 0
        var cnt = 0
        if st.pos < n and s[st.pos] == '.':
            st.pos += 1
            var fd = 0
            while st.pos < n and is_digit(s[st.pos]):
                if cnt < 3:
                    frac = frac * 10 + (int(s[st.pos]) - 48)
                    cnt += 1
                fd += 1
                st.pos += 1
            if fd == 0:
                return false
        while cnt < 3:
            frac = frac * 10
            cnt += 1
        st.thousandths += whole * 1000 + frac
    return true

def parse_subtree(s: list[char], st: var State, depth: int) -> bool:
    """Parse one subtree.

    s: the line's chars.
    st: the state, advanced.
    depth: edges from the root.
    returns: true when the subtree is valid.
    """
    n = len(s)
    if st.pos < n and s[st.pos] == '(':
        st.pos += 1
        st.internal += 1
        while true:
            if not parse_subtree(s, st, depth + 1):
                return false
            if st.pos >= n:
                return false
            if s[st.pos] == ',':
                st.pos += 1
            elif s[st.pos] == ')':
                st.pos += 1
                break
            else:
                return false
        return parse_tail(s, st)
    st.leaves += 1
    st.maxdepth = max(st.maxdepth, depth)
    return parse_tail(s, st)

def process(line: str) -> str:
    """Compute the output line for one tree.

    line: the input line.
    returns: the statistics or `error`.
    """
    s = list(line)
    var st = State()
    if not parse_subtree(s, st, 0):
        return "error"
    if st.pos + 1 != len(s) or s[st.pos] != ';':
        return "error"
    t = st.thousandths
    whole = t / 1000
    frac = t % 1000
    return f"leaves={st.leaves} internal={st.internal} depth={st.maxdepth} length={whole}.{frac:03d}0"

def main() throws IoError:
    """Read lines from stdin and print statistics for each tree.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    for line in lines:
        if line == "":
            continue
        print(process(line))
```