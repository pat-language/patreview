```pat
"""INI configuration parser with validation."""

def is_name(s: str, dot: bool) -> bool:
    """Check that a string is a non-empty run of name characters.

    s: the text.
    dot: whether a dot is allowed.
    returns: true when valid.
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
    """Check a port value.

    v: the value text.
    returns: true when decimal digits with value 1..65535.
    """
    if len(v) == 0 or len(v) > 5:
        return false
    for c in v:
        if c < '0' or c > '9':
            return false
    var n = v.parse_int().unwrap_or(0)
    return n >= 1 and n <= 65535

def main():
    """Read an INI file from stdin, report errors, print sorted form."""
    var text = read_file("/dev/stdin").unwrap_or("")
    var lines = text.split("\n")
    var sections: set[str] = set()
    var flat: dict[str, str] = {}
    var cur = ""
    var have = false
    var errs = 0
    for i in range(len(lines)):
        var raw = lines[i]
        if i == len(lines) - 1 and len(raw) == 0:
            continue
        var n = i + 1
        var t = raw.trim()
        if len(t) == 0 or t.starts_with(";") or t.starts_with("#"):
            continue
        if t.starts_with("["):
            var okh = false
            if len(t) >= 3 and t.ends_with("]"):
                var inner = t.slice(1, len(t) - 1)
                if is_name(inner, true):
                    okh = true
                    cur = inner
                    have = true
                    sections.add(inner)
            if not okh:
                print(f"line {n}: syntax error")
                errs += 1
            continue
        var idx = t.find("=")
        if idx < 0:
            print(f"line {n}: syntax error")
            errs += 1
            continue
        var key = t.byte_slice(0, idx).trim()
        var value = t.byte_slice(idx + 1, t.byte_len()).trim()
        if not is_name(key, false):
            print(f"line {n}: syntax error")
            errs += 1
            continue
        if not have:
            print(f"line {n}: key outside section")
            errs += 1
            continue
        var fk = cur + "\n" + key
        if flat.contains(fk):
            print(f"line {n}: duplicate key {key}")
            errs += 1
            continue
        if key.ends_with("_port") and not valid_port(value):
            print(f"line {n}: invalid port value '{value}'")
            errs += 1
            continue
        if key.ends_with("_enabled") and value != "true" and value != "false":
            print(f"line {n}: invalid boolean '{value}'")
            errs += 1
            continue
        flat.set(fk, value)
    var names = sorted(list(sections))
    var keys = sorted(flat.keys())
    for s in names:
        print(f"[{s}]")
        var prefix = s + "\n"
        for k in keys:
            if k.starts_with(prefix):
                var short = k.slice(len(prefix), len(k))
                var v = flat.get(k).unwrap()
                print(f"{short}={v}")
    if errs > 0:
        exit(2)
```