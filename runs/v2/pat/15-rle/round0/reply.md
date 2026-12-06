```pat
"""Run-length encoding and decoding of lines."""

def digit(c: char) -> int:
    """The value of a decimal digit character.

    c: the character.
    returns: 0 to 9, or -1 when c is not a digit.
    """
    return "0123456789".find(str(c))

def is_symbol(c: char) -> bool:
    """Whether a character is a symbol (ASCII 33..126, not a digit).

    c: the character.
    returns: true for a symbol.
    """
    return c >= '!' and c <= '~' and digit(c) < 0

def encode(line: str) -> Option[str]:
    """Run-length encode a line.

    line: symbols only.
    returns: the encoding, or None when the line has a non-symbol.
    """
    var parts: list[str] = []
    var prev = ' '
    var n = 0
    for c in line:
        if not is_symbol(c):
            return None
        if n > 0 and c == prev:
            n += 1
        else:
            if n > 0:
                parts.append(f"{n}{prev}")
            prev = c
            n = 1
    if n > 0:
        parts.append(f"{n}{prev}")
    return Some("".join(parts))

def decode(line: str) -> Option[str]:
    """Decode a run-length encoded line.

    line: pairs of count and symbol.
    returns: the expansion, or None when the line is malformed.
    """
    var parts: list[str] = []
    var count = 0
    var in_count = false
    for c in line:
        var d = digit(c)
        if d >= 0:
            if not in_count and d == 0:
                return None
            in_count = true
            count = count * 10 + d
        elif is_symbol(c):
            if not in_count:
                return None
            var s = str(c)
            for i in range(count):
                parts.append(s)
            count = 0
            in_count = false
        else:
            return None
    if in_count:
        return None
    return Some("".join(parts))

def main() -> int:
    """Read the mode and lines from stdin and process each.

    returns: the exit status.
    """
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    if len(lines) > 0 and lines[len(lines) - 1] == "":
        lines.pop()
    if len(lines) == 0:
        print("error: unknown mode")
        return 2
    var mode = lines[0]
    if mode != "encode" and mode != "decode":
        print("error: unknown mode")
        return 2
    var failed = false
    for i in range(1, len(lines)):
        var r = encode(lines[i]) if mode == "encode" else decode(lines[i])
        match r:
            case Some(s):
                print(s)
            case None:
                print("error")
                failed = true
    if failed:
        return 1
    return 0
```