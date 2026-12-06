```pat
"""Parse an INI configuration, report errors by line number, print the accepted sections sorted."""

def is_blank(c: char) -> bool:
    """Whether a char is a space or tab.

    c: the char.
    returns: true for blank characters.
    """
    return c == ' ' or c == '\t'

def strip(s: str) -> str:
    """Remove leading and trailing spaces and tabs.

    s: the text.
    returns: the stripped text.
    """
    var a = 0
    var b = len(s)
    while a < b and is_blank(s[a]):
        a += 1
    while b > a and is_blank(s[b - 1]):
        b -= 1
    return s[a:b]

def is_name_char(c: char, dot: bool) -> bool:
    """Whether a char may appear in a name.

    c: the char.
    dot: whether a dot is allowed too.
    returns: true when allowed.
    """
    if (c >= 'a' and c <= 'z') or (c >= 'A' and c <= 'Z') or (c >= '0' and c <= '9') or c == '_':
        return true
    return dot and c == '.'

def valid_name(s: str, dot: bool) -> bool:
    """Whether a name is non-empty and made of allowed chars.

    s: the name.
    dot: whether dots are allowed.
    returns: true when valid.
    """
    if len(s) == 0:
        return false
    for c in s:
        if not is_name_char(c, dot):
            return false
    return true

def valid_port(v: str) -> bool:
    """Whether a value is decimal digits only with value 1..65535.

    v: the value.
    returns: true when a valid port.
    """
    if len(v) == 0:
        return false
    var n = 0
    for c in v:
        if c < '0' or c > '9':
            return false
        n = n * 10 + (int(c) - 48)
        if n > 65535:
            return false
    return n >= 1

def main() throws IoError:
    """Read the configuration from stdin and print the result.

    throws IoError: stdin cannot be read.
    """
    text = read_file("/dev/stdin")?
    var sections: dict[str, dict[str, str]] = {}
    var errors: list[str] = []
    var cur = ""
    var n = 0
    for raw in text.split("\n"):
        n += 1
        t = strip(raw)
        if t == "" or t.starts_with(";") or t.starts_with("#"):
            continue
        if t.starts_with("["):
            if len(t) >= 3 and t.ends_with("]") and valid_name(t[1:len(t) - 1], true):
                cur = t[1:len(t) - 1]
                if cur not in sections:
                    var fresh: dict[str, str] = {}
                    sections.set(cur, move fresh)
            else:
                errors.append(f"line {n}: syntax error")
            continue
        idx = t.find("=")
        if idx < 0:
            errors.append(f"line {n}: syntax error")
            continue
        key = strip(t[0:idx])
        value = strip(t[idx + 1:])
        if not valid_name(key, false):
            errors.append(f"line {n}: syntax error")
            continue
        if cur == "":
            errors.append(f"line {n}: key outside section")
            continue
        if key in sections[cur]:
            errors.append(f"line {n}: duplicate key {key}")
            continue
        if key.ends_with("_port") and not valid_port(value):
            errors.append(f"line {n}: invalid port value '{value}'")
            continue
        if key.ends_with("_enabled") and value != "true" and value != "false":
            errors.append(f"line {n}: invalid boolean '{value}'")
            continue
        sections[cur].set(key, value)
    for e in errors:
        print(e)
    for name in sorted(sections.keys()):
        print(f"[{name}]")
        for k in sorted(sections[name].keys()):
            print(f"{k}={sections[name][k]}")
    if len(errors) > 0:
        exit(2)
```