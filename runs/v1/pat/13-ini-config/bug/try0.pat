"""INI configuration parser with validation."""

extern "C":
    fn exit(code: int32)

def is_name(s: str, dot: bool) -> bool:
    """Check that a string is a non-empty name of allowed characters.

    s: the text to check.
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
    returns: true when digits only and 1..65535.
    """
    if len(v) == 0:
        return false
    for c in v:
        if c < '0' or c > '9':
            return false
    match v.parse_int():
        case Some(n):
            return n >= 1 and n <= 65535
        case None:
            return false

def main():
    """Read an INI file from stdin, report errors, print sorted config."""
    var text = read_file("/dev/stdin").unwrap()
    var lines = text.split("\n")
    var errs: list[str] = []
    var sections: set[str] = set()
    var entries: dict[str, str] = {}
    var cur = ""
    var has_cur = false
    for i in range(len(lines)):
        var n = i + 1
        var t = lines[i].trim()
        if len(t) == 0 or t.starts_with(";") or t.starts_with("#"):
            continue
        if t.starts_with("["):
            if len(t) >= 3 and t.ends_with("]") and is_name(t.slice(1, len(t) - 1), true):
                cur = t.slice(1, len(t) - 1)
                has_cur = true
                sections.add(cur)
            else:
                errs.append(f"line {n}: syntax error")
            continue
        var idx = t.find("=")
        if idx < 0:
            errs.append(f"line {n}: syntax error")
            continue
        var key = t.slice(0, idx).trim()
        var value = t.slice(idx + 1, len(t)).trim()
        if not is_name(key, false):
            errs.append(f"line {n}: syntax error")
            continue
        if not has_cur:
            errs.append(f"line {n}: key outside section")
            continue
        var full = cur + "\n" + key
        if entries.contains(full):
            errs.append(f"line {n}: duplicate key {key}")
            continue
        entries.set(full, value)
        if key.ends_with("_port") and not valid_port(value):
            errs.append(f"line {n}: invalid port value '{value}'")
            continue
        if key.ends_with("_enabled") and value != "true" and value != "false":
            errs.append(f"line {n}: invalid boolean '{value}'")
            continue
        entries.set(full, value)
    for e in errs:
        print(e)
    for s in sorted(sections):
        print(f"[{s}]")
        var prefix = s + "\n"
        var keys: list[str] = []
        for k in entries.keys():
            if k.starts_with(prefix):
                keys.append(k.slice(len(prefix), len(k)))
        for k in sorted(keys):
            print(f"{k}={entries[prefix + k]}")
    if len(errs) > 0:
        unsafe:
            exit(2)
