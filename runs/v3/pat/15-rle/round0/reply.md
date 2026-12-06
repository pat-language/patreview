```pat
"""Run-length encoding and decoding of input lines."""

def is_symbol(b: int) -> bool:
    """Tell whether a byte is a symbol (33..126, not a digit).

    b: the byte value.
    returns: true for a symbol.
    """
    return b >= 33 and b <= 126 and not (b >= 48 and b <= 57)

def encode(s: str) -> Option[str]:
    """Run-length encode a line.

    s: the line.
    returns: the encoding, or None if the line has a non-symbol.
    """
    n = s.byte_len()
    for i in range(n):
        if not is_symbol(int(s.byte(i))):
            return None
    var parts: list[str] = []
    var i = 0
    while i < n:
        var j = i
        while j < n and s.byte(j) == s.byte(i):
            j += 1
        parts.append(f"{j - i}{s[i]}")
        i = j
    return Some("".join(parts))

def decode(s: str) -> Option[str]:
    """Run-length decode a line.

    s: the line.
    returns: the decoded text, or None if the line is malformed.
    """
    n = s.byte_len()
    var parts: list[str] = []
    var i = 0
    while i < n:
        first = int(s.byte(i))
        if first < 49 or first > 57:
            return None
        var cnt = 0
        while i < n and int(s.byte(i)) >= 48 and int(s.byte(i)) <= 57:
            cnt = cnt * 10 + int(s.byte(i)) - 48
            i += 1
        if i >= n:
            return None
        if not is_symbol(int(s.byte(i))):
            return None
        c = str(s[i])
        for k in range(cnt):
            parts.append(c)
        i += 1
    return Some("".join(parts))

def main():
    """Read the mode and lines from stdin and process them."""
    text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    lines.pop()
    var mode = ""
    if len(lines) > 0:
        mode = lines[0]
    if mode != "encode" and mode != "decode":
        print("error: unknown mode")
        exit(2)
    var bad = false
    for k in range(1, len(lines)):
        var r: Option[str] = None
        if mode == "encode":
            r = encode(lines[k])
        else:
            r = decode(lines[k])
        match r:
            case Some(t):
                print(t)
            case None:
                print("error")
                bad = true
    if bad:
        exit(1)
    exit(0)
```