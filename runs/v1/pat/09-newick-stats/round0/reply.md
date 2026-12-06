```pat
"""Newick tree statistics."""

class P:
    """Parser state for one Newick line.

    cs: the characters of the line.
    pos: the current position.
    leaves: leaves seen.
    internal: internal nodes seen.
    total: sum of branch lengths in thousandths.
    ok: false once the line is invalid.
    maxd: the deepest node depth.
    """
    cs: list[char]
    pos: int
    leaves: int
    internal: int
    total: int
    ok: bool
    maxd: int

    def digits(var self) -> int:
        """Read a run of digits, accumulating the integer part.

        returns: the value read, or -1 when no digit is present.
        """
        var n = len(self.cs)
        var count = 0
        var v = 0
        while self.pos < n:
            var d = digit(self.cs[self.pos])
            if d < 0:
                break
            v = v * 10 + d
            self.pos += 1
            count += 1
        if count == 0:
            return -1
        return v

    def frac(var self) -> int:
        """Read fraction digits and scale them to thousandths.

        returns: the thousandths, or -1 when no digit is present.
        """
        var n = len(self.cs)
        var count = 0
        var v = 0
        while self.pos < n:
            var d = digit(self.cs[self.pos])
            if d < 0:
                break
            if count < 3:
                v = v * 10 + d
            self.pos += 1
            count += 1
        if count == 0:
            return -1
        var k = count
        if k > 3:
            k = 3
        while k < 3:
            v = v * 10
            k += 1
        return v

    def subtree(var self, depth: int):
        """Parse one subtree.

        depth: the depth of this node.
        """
        var n = len(self.cs)
        if depth > self.maxd:
            self.maxd = depth
        if self.pos < n and self.cs[self.pos] == '(':
            self.pos += 1
            self.internal += 1
            while true:
                self.subtree(depth + 1)
                if not self.ok:
                    return
                if self.pos >= n:
                    self.ok = false
                    return
                var c = self.cs[self.pos]
                if c == ',':
                    self.pos += 1
                elif c == ')':
                    self.pos += 1
                    break
                else:
                    self.ok = false
                    return
        else:
            self.leaves += 1
        while self.pos < n and is_name(self.cs[self.pos]):
            self.pos += 1
        if self.pos < n and self.cs[self.pos] == ':':
            self.pos += 1
            var whole = self.digits()
            if whole < 0:
                self.ok = false
                return
            var f = 0
            if self.pos < n and self.cs[self.pos] == '.':
                self.pos += 1
                f = self.frac()
                if f < 0:
                    self.ok = false
                    return
            self.total += whole * 1000 + f

def digit(c: char) -> int:
    """The value of a decimal digit character.

    c: the character.
    returns: 0 to 9, or -1 when c is not a digit.
    """
    if c >= '0' and c <= '9':
        return "0123456789".find(str(c))
    return -1

def is_name(c: char) -> bool:
    """Whether a character may appear in a name.

    c: the character.
    returns: true for letters, digits and underscore.
    """
    return (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'

def process(line: str) -> str:
    """Compute the output line for one input line.

    line: a non-empty line.
    returns: the statistics or `error`.
    """
    var p = P(list(line), 0, 0, 0, 0, true, 0)
    p.subtree(0)
    var n = len(p.cs)
    if not p.ok or p.pos >= n or p.cs[p.pos] != ';' or p.pos + 1 != n:
        return "error"
    var whole = p.total / 1000
    var fr = p.total % 1000
    var fs = str(fr)
    while len(fs) < 3:
        fs = "0" + fs
    return f"leaves={p.leaves} internal={p.internal} depth={p.maxd} length={whole}.{fs}0"

def main() throws IoError:
    """Read trees from stdin and print their statistics."""
    var text = read_file("/dev/stdin")?
    for line in text.split("\n"):
        if len(line) == 0:
            continue
        print(process(line))
```