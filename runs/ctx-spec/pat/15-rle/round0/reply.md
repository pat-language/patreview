```pat
"""Run-length encoding and decoding of input lines."""

def is_sym(b: int) -> bool:
    """Tell whether a byte is a symbol.

    b: the byte value.
    returns: true for codes 33 to 126 that are not digits.
    """
    return b >= 33 and b <= 126 and not (b >= 48 and b <= 57)

def encode(s: str) -> Option[str]:
    """Run-length encode a line.

    s: the line.
    returns: the encoding, or None if the line has a non-symbol.
    """
    var parts: list[str] = []
    var i = 0
    let_n = len(s)
    while i < let_n:
        b = int(s.byte(i))
        if not is_sym(b):
            return None
        var j = i
        while j < let_n and int(s.byte(j)) == b:
            j += 1
        parts.append(f"{j - i}")
        parts.append(s.byte_slice(i, i + 1))
        i = j
    return Some("".join(parts))

def decode(s: str) -> Option[str]:
    """Decode a run-length encoded line.

    s: the line.
    returns: the decoded text, or None if the line is malformed.
    """
    var parts: list[str] = []
    var i = 0
    n = len(s)
    while i < n:
        d = int(s.byte(i))
        if d < 49 or d > 57:
            return None
        var count = 0
        while i < n and int(s.byte(i)) >= 48 and int(s.byte(i)) <= 57:
            count = count * 10 + (int(s.byte(i)) - 48)
            if count > 1000000000:
                return None
            i += 1
        if i >= n:
            return None
        if not is_sym(int(s.byte(i))):
            return None
        sym = s.byte_slice(i, i + 1)
        for k in range(count):
            parts.append(sym)
        i += 1
    return Some("".join(parts))

def main() -> int:
    """Read the mode and lines from stdin and process them.

    returns: the exit status.
    """
    text = read_file("/dev/stdin").unwrap_or("")
    lines = text.split("\n")
    mode = lines[0]
    if mode != "encode" and mode != "decode":
        print("error: unknown mode")
        return 2
    var bad = false
    for k in range(1, len(lines) - 1):
        var r: Option[str] = None
        if mode == "encode":
            r = encode(lines[k])
        else:
            r = decode(lines[k])
        match r:
            case Some(v):
                print(v)
            case None:
                bad = true
                print("error")
    if bad:
        return 1
    return 0
```