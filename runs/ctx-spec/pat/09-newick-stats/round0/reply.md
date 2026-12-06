```pat
"""Newick tree statistics."""

class P:
    """A Newick parser with running statistics.

    chars: the line's characters.
    pos: the current position.
    leaves: leaves seen.
    internal: internal nodes seen.
    maxd: the deepest node seen.
    total: sum of lengths in thousandths.
    num: the last number read.
    cnt: digits in the last number read.
    """
    chars: list[char]
    pos: int = 0
    leaves: int = 0
    internal: int = 0
    maxd: int = 0
    total: int = 0
    num: int = 0
    cnt: int = 0

    def read_digits(var self):
        """Read a run of digits into num and cnt."""
        self.num = 0
        self.cnt = 0
        var n = len(self.chars)
        while self.pos < n:
            var d = digit(self.chars[self.pos])
            if d < 0:
                break
            self.num = self.num * 10 + d
            self.cnt += 1
            self.pos += 1

    def parse_subtree(var self, d: int) -> bool:
        """Parse one subtree.

        d: its depth.
        returns: whether it is valid.
        """
        if d > self.maxd:
            self.maxd = d
        var n = len(self.chars)
        if self.pos < n and self.chars[self.pos] == '(':
            self.pos += 1
            self.internal += 1
            while true:
                if not self.parse_subtree(d + 1):
                    return false
                if self.pos >= n:
                    return false
                var c = self.chars[self.pos]
                if c == ',':
                    self.pos += 1
                    continue
                if c == ')':
                    self.pos += 1
                    break
                return false
        else:
            self.leaves += 1
        while self.pos < n and is_name(self.chars[self.pos]):
            self.pos += 1
        if self.pos < n and self.chars[self.pos] == ':':
            self.pos += 1
            self.read_digits()
            if self.cnt == 0:
                return false
            var ip = self.num
            var frac = 0
            if self.pos < n and self.chars[self.pos] == '.':
                self.pos += 1
                self.read_digits()
                if self.cnt == 0 or self.cnt > 3:
                    return false
                frac = self.num
                for i in range(3 - self.cnt):
                    frac = frac * 10
            self.total += ip * 1000 + frac
        return true

def digit(c: char) -> int:
    """Digit value of a character.

    c: the character.
    returns: 0 to 9, or -1 when not a digit.
    """
    return "0123456789".find(str(c))

def is_name(c: char) -> bool:
    """Whether a character may be in a name.

    c: the character.
    returns: true for letters, digits and underscore.
    """
    if digit(c) >= 0:
        return true
    if c >= 'a' and c <= 'z':
        return true
    if c >= 'A' and c <= 'Z':
        return true
    return c == '_'

def main():
    """Read trees from stdin and print their statistics."""
    var text = read_file("/dev/stdin").unwrap_or("")
    for line in text.split("\n"):
        if len(line) == 0:
            continue
        var p = P(list(line))
        var ok = p.parse_subtree(0)
        var n = len(p.chars)
        if ok and p.pos < n and p.chars[p.pos] == ';' and p.pos + 1 == n:
            var whole = p.total / 1000
            var frac = p.total % 1000
            print(f"leaves={p.leaves} internal={p.internal} depth={p.maxd} length={whole}.{frac:03d}0")
        else:
            print("error")
```