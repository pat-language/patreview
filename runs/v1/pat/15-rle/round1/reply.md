The runtime already declares `fflush` with a different signature, so I dropped my own declaration. To flush stdout before `exit`, the program now calls `eprint("")`, which flushes stdout first and only writes an empty line to stderr. I haven't compiled or run it.

```pat
"""Run-length encoding and decoding of lines read from stdin."""

extern "C":
    fn exit(code: int)

def is_symbol(b: int) -> bool:
    """Tell whether a byte is a symbol (33..126, not a digit).

    b: the byte value.
    returns: true for a symbol.
    """
    return b >= 33 and b <= 126 and not (b >= 48 and b <= 57)

def encode(line: str) -> Option[str]:
    """Run-length encode a line.

    line: symbols only.
    returns: the encoding, or None on an invalid line.
    """
    var n = line.byte_len()
    var parts: list[str] = []
    var i = 0
    while i < n:
        var b = int(line.byte(i))
        if not is_symbol(b):
            return None
        var j = i
        while j < n and int(line.byte(j)) == b:
            j += 1
        parts.append(str(j - i) + line.byte_slice(i, i + 1))
        i = j
    return Some("".join(parts))

def decode(line: str) -> Option[str]:
    """Decode a run-length encoded line.

    line: pairs of count and symbol.
    returns: the expansion, or None on an invalid line.
    """
    var n = line.byte_len()
    var parts: list[str] = []
    var i = 0
    while i < n:
        var b = int(line.byte(i))
        if b < 49 or b > 57:
            return None
        var cnt = 0
        while i < n and int(line.byte(i)) >= 48 and int(line.byte(i)) <= 57:
            cnt = cnt * 10 + (int(line.byte(i)) - 48)
            i += 1
        if i >= n:
            return None
        if not is_symbol(int(line.byte(i))):
            return None
        var sym = line.byte_slice(i, i + 1)
        i += 1
        for k in range(cnt):
            parts.append(sym)
    return Some("".join(parts))

def main():
    """Read the mode and lines, print the results, set the exit code."""
    var text = read_file("/dev/stdin").unwrap()
    var lines = text.split("\n")
    var mode = lines[0]
    var code = 0
    if mode != "encode" and mode != "decode":
        print("error: unknown mode")
        code = 2
    else:
        var out: list[str] = []
        for k in range(1, len(lines) - 1):
            var r: Option[str] = None
            if mode == "encode":
                r = encode(lines[k])
            else:
                r = decode(lines[k])
            match r:
                case Some(s):
                    out.append(s.clone())
                case None:
                    out.append("error")
                    code = 1
        for o in out:
            print(o)
    if code != 0:
        eprint("")
        unsafe:
            exit(code)
```