```pat
"""INI configuration parser with validation."""

from std.fs import read_file


def is_blank(c: char) -> bool:
    """Tell whether a character is a space or a tab.

    c: the character.
    returns: true for a blank.
    """
    return c == ' ' or c == '\t'


def strip(s: str) -> str:
    """Strip leading and trailing blanks.

    s: the text.
    returns: the stripped text.
    """
    var i = 0
    var j = len(s)
    while i < j and is_blank(s[i]):
        i += 1
    while j > i and is_blank(s[j - 1]):
        j -= 1
    return s.slice(i, j)


def name_ok(s: str, dot: bool) -> bool:
    """Check a name's characters.

    s: the name.
    dot: whether a dot is allowed.
    returns: true when non-empty and every character is allowed.
    """
    if len(s) == 0:
        return false
    for c in s:
        var ok = (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_'
        if dot and c == '.':
            ok = true
        if not ok:
            return false
    return true


def port_ok(v: str) -> bool:
    """Check a port value.

    v: the value.
    returns: true for decimal digits with value 1..65535.
    """
    if len(v) == 0 or len(v) > 9:
        return false
    for c in v:
        if c < '0' or c > '9':
            return false
    var n = v.parse_int().unwrap_or(0)
    return n >= 1 and n <= 65535


def main() -> int:
    """Read the INI text from stdin, report errors, print the sorted result."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    var errors: list[str] = []
    var sections: set[str] = set()
    var entries: dict[str, str] = {}
    var current = ""
    var has_sec = false
    var no = 0
    for line in lines:
        no += 1
        var t = strip(line)
        if len(t) == 0 or t[0] == ';' or t[0] == '#':
            continue
        if t[0] == '[':
            var n = len(t)
            if t[n - 1] == ']' and n >= 3 and name_ok(t.slice(1, n - 1), true):
                current = t.slice(1, n - 1)
                has_sec = true
                sections.add(current)
            else:
                errors.append(f"line {no}: syntax error")
            continue
        var idx = t.find("=")
        if idx < 0:
            errors.append(f"line {no}: syntax error")
            continue
        var key = strip(t.slice(0, idx))
        var value = strip(t.slice(idx + 1, len(t)))
        if not name_ok(key, false):
            errors.append(f"line {no}: syntax error")
            continue
        if not has_sec:
            errors.append(f"line {no}: key outside section")
            continue
        var full = current + "=" + key
        if entries.contains(full):
            errors.append(f"line {no}: duplicate key {key}")
            continue
        if key.ends_with("_port") and not port_ok(value):
            errors.append(f"line {no}: invalid port value '{value}'")
            continue
        if key.ends_with("_enabled") and value != "true" and value != "false":
            errors.append(f"line {no}: invalid boolean '{value}'")
            continue
        entries.set(full, value)
    for e in errors:
        print(e)
    var names = sorted(list(sections))
    var fulls = sorted(entries.keys())
    for s in names:
        print(f"[{s}]")
        var prefix = s + "="
        for f in fulls:
            if f.starts_with(prefix):
                var k = f.slice(len(prefix), len(f))
                print(f"{k}={entries.get(f).unwrap()}")
    if len(errors) > 0:
        return 2
    return 0
```