The compiler error came from `//`, which pat doesn't have (integer `/` already truncates). I now compute the integer and fractional parts into variables before the f-string.

```pat
"""Newick tree statistics."""

class Parser:
    """A recursive-descent Newick parser that collects statistics.

    s: the line.
    n: its length in bytes.
    pos: the current offset.
    leaves: leaves seen.
    internal: internal nodes seen.
    maxd: the deepest leaf.
    total: the sum of branch lengths in thousandths.
    dv: the value of the last digit run.
    dn: the length of the last digit run.
    """
    s: str
    n: int
    pos: int
    leaves: int
    internal: int
    maxd: int
    total: int
    dv: int
    dn: int

    def peek(self) -> int:
        """The byte at the current offset.

        returns: the byte, or -1 at the end.
        """
        if self.pos >= self.n:
            return -1
        return int(self.s.byte(self.pos))

    def digits(var self) -> bool:
        """Read one or more digits into dv and dn.

        returns: true when at least one digit was read.
        """
        self.dv = 0
        self.dn = 0
        while true:
            var c = self.peek()
            if c >= 48 and c <= 57:
                self.dv = self.dv * 10 + (c - 48)
                self.dn += 1
                self.pos += 1
            else:
                break
        return self.dn > 0

    def length(var self) -> bool:
        """Read a branch length after a colon and add it to the total.

        returns: true when well-formed.
        """
        if not self.digits():
            return false
        var t = self.dv * 1000
        if self.peek() == 46:
            self.pos += 1
            if not self.digits():
                return false
            var f = self.dv
            var k = self.dn
            while k < 3:
                f = f * 10
                k += 1
            while k > 3:
                f = f / 10
                k -= 1
            t += f
        self.total += t
        return true

    def subtree(var self, depth: int) -> bool:
        """Parse one subtree.

        depth: the edges from the root to this node.
        returns: true when well-formed.
        """
        if self.peek() == 40:
            self.pos += 1
            self.internal += 1
            while true:
                if not self.subtree(depth + 1):
                    return false
                var c = self.peek()
                if c == 44:
                    self.pos += 1
                elif c == 41:
                    self.pos += 1
                    break
                else:
                    return false
        else:
            self.leaves += 1
            if depth > self.maxd:
                self.maxd = depth
        while true:
            var c = self.peek()
            var ok = (c >= 48 and c <= 57) or (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or c == 95
            if ok:
                self.pos += 1
            else:
                break
        if self.peek() == 58:
            self.pos += 1
            if not self.length():
                return false
        return true

def main():
    """Read lines from stdin and print tree statistics."""
    var text = read_file("/dev/stdin").unwrap_or("")
    for line in text.split("\n"):
        if line.byte_len() == 0:
            continue
        var p = Parser(line, line.byte_len(), 0, 0, 0, 0, 0, 0, 0)
        var ok = p.subtree(0)
        if ok and p.peek() == 59 and p.pos + 1 == p.n:
            var ip = p.total / 1000
            var fp = p.total % 1000
            var lv = p.leaves
            var it = p.internal
            var dp = p.maxd
            print(f"leaves={lv} internal={it} depth={dp} length={ip}.{fp:03d}0")
        else:
            print("error")
```