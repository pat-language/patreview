```pat
"""Newick tree statistics."""

class Parser:
    """A recursive-descent Newick parser that collects statistics.

    s: the line.
    pos: the current byte offset.
    leaves: leaves counted.
    internal: internal nodes counted.
    milli: sum of lengths in thousandths.
    ok: false once the line is invalid.
    dv: value of the last digit run.
    """
    s: str
    pos: int
    leaves: int
    internal: int
    milli: int
    ok: bool
    dv: int

    def at(self, i: int) -> int:
        """The byte at an offset, or -1 past the end.

        i: the offset.
        returns: the byte value or -1.
        """
        if i >= self.s.byte_len():
            return -1
        return int(self.s.byte(i))

    def name(var self):
        """Skip a name."""
        while true:
            var c = self.at(self.pos)
            if (c >= 48 and c <= 57) or (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or c == 95:
                self.pos += 1
            else:
                return

    def digits(var self) -> int:
        """Read a run of digits into dv, keeping three fraction digits' worth.

        returns: how many digits were read.
        """
        var n = 0
        var v = 0
        while true:
            var c = self.at(self.pos)
            if c >= 48 and c <= 57:
                if n < 3:
                    v = v * 10 + (c - 48)
                n += 1
                self.pos += 1
            else:
                break
        self.dv = v
        return n

    def length(var self):
        """Parse an optional length and add it to the total."""
        if self.at(self.pos) != 58:
            return
        self.pos += 1
        # integer part: need full value, so parse manually
        var start = self.pos
        var ip = 0
        while true:
            var c = self.at(self.pos)
            if c >= 48 and c <= 57:
                ip = ip * 10 + (c - 48)
                self.pos += 1
            else:
                break
        if self.pos == start:
            self.ok = false
            return
        var frac = 0
        if self.at(self.pos) == 46:
            self.pos += 1
            var k = self.digits()
            if k == 0:
                self.ok = false
                return
            frac = self.dv
            var kk = k
            if kk > 3:
                kk = 3
            while kk < 3:
                frac = frac * 10
                kk += 1
        self.milli += ip * 1000 + frac

    def subtree(var self) -> int:
        """Parse one subtree.

        returns: its depth in edges.
        """
        if self.at(self.pos) == 40:
            self.pos += 1
            self.internal += 1
            var maxd = 0
            while true:
                var d = self.subtree()
                if not self.ok:
                    return 0
                if d + 1 > maxd:
                    maxd = d + 1
                var c = self.at(self.pos)
                if c == 44:
                    self.pos += 1
                elif c == 41:
                    self.pos += 1
                    break
                else:
                    self.ok = false
                    return 0
            self.name()
            self.length()
            return maxd
        self.leaves += 1
        self.name()
        self.length()
        return 0

def process(line: str) -> str:
    """Compute the output line for one tree.

    line: the input line.
    returns: the statistics or error.
    """
    var p = Parser(line, 0, 0, 0, 0, true, 0)
    var d = p.subtree()
    if not p.ok:
        return "error"
    if p.at(p.pos) != 59 or p.pos + 1 != line.byte_len():
        return "error"
    var whole = p.milli / 1000
    var fs = str(p.milli % 1000)
    while fs.byte_len() < 3:
        fs = "0" + fs
    return f"leaves={p.leaves} internal={p.internal} depth={d} length={whole}.{fs}0"

def main():
    """Read trees from stdin and print their statistics."""
    var text = read_file("/dev/stdin").unwrap_or("")
    for line in text.split("\n"):
        if line.byte_len() == 0:
            continue
        print(process(line))
```