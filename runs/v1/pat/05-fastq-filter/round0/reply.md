```pat
"""FASTQ filter by length and mean quality."""

extern "C":
    fn exit(code: int32)

def valid_seq(s: str) -> bool:
    """Check that a sequence holds only A C G T N.

    s: the sequence.
    returns: true when valid.
    """
    for i in range(s.byte_len()):
        var b = int(s.byte(i))
        if b != 65 and b != 67 and b != 71 and b != 84 and b != 78:
            return false
    return true

def valid_qual(q: str) -> bool:
    """Check that every quality character has code 33 to 126.

    q: the quality line.
    returns: true when valid.
    """
    for i in range(q.byte_len()):
        var b = int(q.byte(i))
        if b < 33 or b > 126:
            return false
    return true

def fail(r: int):
    """Report a malformed record and exit with code 2.

    r: the record number.
    """
    eprint(f"error: malformed record {r}")
    unsafe:
        exit(2)

def main():
    """Filter the FASTQ records read from stdin."""
    var text = read_file("/dev/stdin").unwrap()
    var lines = text.split("\n")
    if len(lines) > 0 and lines[len(lines) - 1] == "":
        lines.pop()
    var n = len(lines)
    if n == 0:
        return
    var head = lines[0].split(" ")
    var minlen = head[0].parse_int().unwrap()
    var minq = head[1].parse_int().unwrap()
    var r = 1
    var start = 1
    while start < n:
        if start + 3 >= n:
            fail(r)
            return
        var a = lines[start]
        var s = lines[start + 1]
        var p = lines[start + 2]
        var q = lines[start + 3]
        if not a.starts_with("@") or not p.starts_with("+") or not valid_seq(s):
            fail(r)
            return
        if q.byte_len() != s.byte_len() or not valid_qual(q):
            fail(r)
            return
        var l = s.byte_len()
        var total = 0
        for i in range(l):
            total += int(q.byte(i)) - 33
        if l >= minlen and total >= minq * l:
            print(a)
            print(s)
            print("+")
            print(q)
        r += 1
        start += 4
```