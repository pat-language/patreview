```pat
"""INI configuration parser with validation."""


def is_name(s: str, dot: bool) -> bool:
    """Check that a string is a non-empty name of allowed characters.

    s: the text to check.
    dot: whether `.` is allowed besides letters, digits and `_`.
    returns: true when s is a valid name.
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


def valid_port(v: str) -> bool:
    """Check that a value is decimal digits spelling 1..65535.

    v: the value.
    returns: true when it is a valid port.
    """
    if len(v) == 0:
        return false
    for c in v:
        if c < '0' or c > '9':
            return false
    var n = v.parse_int().unwrap_or(0)
    return n >= 1 and n <= 65535


def main() -> int:
    """Parse an INI configuration from stdin and print it sorted.

    returns: 2 when there was an error, else 0.
    """
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    var cur = ""
    var have = false
    var errs: list[str] = []
    var sections: set[str] = set()
    var entries: dict[str, str] = {}
    for i in range(len(lines)):
        var t = lines[i].trim()
        if len(t) == 0 or t.starts_with(";") or t.starts_with("#"):
            continue
        var msg = ""
        if t.starts_with("["):
            if t.ends_with("]") and len(t) >= 3 and is_name(t.slice(1, len(t) - 1), true):
                cur = t.slice(1, len(t) - 1)
                have = true
                sections.add(cur)
            else:
                msg = "syntax error"
        else:
            var idx = t.find("=")
            if idx < 0:
                msg = "syntax error"
            else:
                var key = t.slice(0, idx).trim()
                var value = t.slice(idx + 1, len(t)).trim()
                var ck = cur + "\n" + key
                if not is_name(key, false):
                    msg = "syntax error"
                elif not have:
                    msg = "key outside section"
                elif entries.contains(ck):
                    msg = f"duplicate key {key}"
                elif key.ends_with("_port") and not valid_port(value):
                    msg = f"invalid port value '{value}'"
                elif key.ends_with("_enabled") and value != "true" and value != "false":
                    msg = f"invalid boolean '{value}'"
                else:
                    entries.set(ck, value)
        if len(msg) > 0:
            errs.append(f"line {i + 1}: {msg}")
    for e in errs:
        print(e)
    var keys = sorted(entries.keys())
    for sec in sorted(sections):
        print(f"[{sec}]")
        var prefix = sec + "\n"
        for ck in keys:
            if ck.starts_with(prefix):
                var k = ck.slice(len(prefix), len(ck))
                print(f"{k}={entries.get(ck).unwrap()}")
    if len(errs) > 0:
        return 2
    return 0
```