```pat
"""Run-length encoding and decoding of each stdin line."""

def is_symbol(c: char) -> bool:
    """Tell whether a char is a symbol (printable, not blank, not a digit).

    c: the char.
    returns: true for a symbol.
    """
    code = int(c)
    return code >= 33 and code <= 126 and not (c >= '0' and c <= '9')

def encode(line: str) -> Option[str]:
    """Run-length encode a line.

    line: the input line.
    returns: the encoding, or None for an invalid line.
    """
    cs = list(line)
    var out = ""
    var i = 0
    while i < len(cs):
        c = cs[i]
        if not is_symbol(c):
            return None
        var j = i
        while j < len(cs) and cs[j] == c:
            j += 1
        out += str(j - i)
        out += str(c)
        i = j
    return Some(out)

def decode(line: str) -> Option[str]:
    """Decode a run-length encoded line.

    line: the input line.
    returns: the decoded text, or None for an invalid line.
    """
    cs = list(line)
    n = len(cs)
    var out = ""
    var i = 0
    while i < n:
        c = cs[i]
        if not (c >= '1' and c <= '9'):
            return None
        var count = 0
        while i < n and cs[i] >= '0' and cs[i] <= '9':
            count = count * 10 + int(cs[i]) - 48
            i += 1
        if i >= n:
            return None
        s = cs[i]
        if not is_symbol(s):
            return None
        i += 1
        for _ in range(count):
            out += str(s)
    return Some(out)

def main() throws IoError:
    """Read stdin, process each line per the mode, print results.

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
        var r: Option[str] = None
        if mode == "encode":
            r = encode(line)
        else:
            r = decode(line)
        match r:
            case Some(v):
                print(v)
            case None:
                bad = true
                print("error")
    if bad:
        exit(1)
```