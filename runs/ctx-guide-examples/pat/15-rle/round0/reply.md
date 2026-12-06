```pat
"""Run-length encode or decode each stdin line, depending on the mode on the first line."""

def is_digit(c: char) -> bool:
    """Whether a char is a decimal digit.

    c: the char.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def is_symbol(c: char) -> bool:
    """Whether a char is a symbol (printable, not space, not digit).

    c: the char.
    returns: true for a symbol.
    """
    n = int(c)
    return n >= 33 and n <= 126 and not is_digit(c)

def encode(line: str) -> Option[str]:
    """Run-length encode a line.

    line: symbols only.
    returns: the encoding, None when the line has a non-symbol.
    """
    chars = list(line)
    n = len(chars)
    var out = ""
    var i = 0
    while i < n:
        c = chars[i]
        if not is_symbol(c):
            return None
        var j = i
        while j < n and chars[j] == c:
            j += 1
        out += f"{j - i}{c}"
        i = j
    return Some(out)

def decode(line: str) -> Option[str]:
    """Decode a run-length encoded line.

    line: pairs of count and symbol.
    returns: the expansion, None when the line is malformed.
    """
    chars = list(line)
    n = len(chars)
    var out = ""
    var i = 0
    while i < n:
        c = chars[i]
        if c < '1' or c > '9':
            return None
        var count = 0
        while i < n and is_digit(chars[i]):
            count = count * 10 + int(chars[i]) - 48
            i += 1
        if i >= n:
            return None
        s = chars[i]
        if not is_symbol(s):
            return None
        i += 1
        for _ in range(count):
            out += str(s)
    return Some(out)

def main() throws IoError:
    """Read the mode and lines, print the results.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    if len(lines) == 0:
        print("error: unknown mode")
        exit(2)
    mode = lines[0]
    if mode != "encode" and mode != "decode":
        print("error: unknown mode")
        exit(2)
    var bad = false
    for i in range(1, len(lines)):
        line = lines[i]
        r = encode(line) if mode == "encode" else decode(line)
        match r:
            case Some(v):
                print(v)
            case None:
                print("error")
                bad = true
    if bad:
        exit(1)
```