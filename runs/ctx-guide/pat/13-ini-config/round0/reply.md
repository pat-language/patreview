```pat
"""INI configuration parser with validation."""

def is_name_char(c: char, allow_dot: bool) -> bool:
    """Tell whether a character may appear in a name.

    c: the character.
    allow_dot: whether a dot is allowed.
    returns: true if allowed.
    """
    if (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_':
        return true
    if allow_dot and c == '.':
        return true
    return false

def valid_name(s: str, allow_dot: bool) -> bool:
    """Check a non-empty name.

    s: the text.
    allow_dot: whether a dot is allowed.
    returns: true if valid.
    """
    if len(s) == 0:
        return false
    for c in s:
        if not is_name_char(c, allow_dot):
            return false
    return true

def valid_port(v: str) -> bool:
    """Check a port value.

    v: the text.
    returns: true if digits only and within 1..65535.
    """
    if len(v) == 0 or len(v) > 5:
        return false
    for c in v:
        if c < '0' or c > '9':
            return false
    n = int(v)
    return n >= 1 and n <= 65535

def main() throws IoError:
    """Read stdin, validate the INI text and print the result.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    var sections: dict[str, dict[str, str]] = {}
    var cur = ""
    var has_cur = false
    var errors = 0
    for i, line in enumerate(lines, 1):
        t = line.trim()
        if len(t) == 0 or t.starts_with(";") or t.starts_with("#"):
            continue
        if t.starts_with("["):
            ok = len(t) >= 3 and t.ends_with("]")
            if ok:
                inner = t[1:len(t) - 1]
                if valid_name(inner, true):
                    cur = inner
                    has_cur = true
                    if not (inner in sections):
                        var empty: dict[str, str] = {}
                        sections.set(inner, move empty)
                    continue
            print(f"line {i}: syntax error")
            errors += 1
            continue
        idx = t.find("=")
        if idx < 0:
            print(f"line {i}: syntax error")
            errors += 1
            continue
        key = t[0:idx].trim()
        value = t[idx + 1:].trim()
        if not valid_name(key, false):
            print(f"line {i}: syntax error")
            errors += 1
            continue
        if not has_cur:
            print(f"line {i}: key outside section")
            errors += 1
            continue
        if key in sections[cur]:
            print(f"line {i}: duplicate key {key}")
            errors += 1
            continue
        if key.ends_with("_port") and not valid_port(value):
            print(f"line {i}: invalid port value '{value}'")
            errors += 1
            continue
        if key.ends_with("_enabled") and value != "true" and value != "false":
            print(f"line {i}: invalid boolean '{value}'")
            errors += 1
            continue
        sections[cur][key] = value
    for name in sorted(sections.keys()):
        print(f"[{name}]")
        for k in sorted(sections[name].keys()):
            v = sections[name][k]
            print(f"{k}={v}")
    if errors > 0:
        exit(2)
```