"""Convert a small Markdown dialect to HTML."""

def esc(c: char) -> str:
    """Escape one character for HTML.

    c: the character.
    returns: its HTML text.
    """
    if c == '&':
        return "&amp;"
    if c == '<':
        return "&lt;"
    if c == '>':
        return "&gt;"
    if c == '"':
        return "&quot;"
    return str(c)

def esc_str(s: str) -> str:
    """Escape a string for HTML.

    s: the text.
    returns: the escaped text.
    """
    var out = ""
    for c in s:
        out += esc(c)
    return out

def find_from(s: str, c: char, start: int) -> int:
    """Find a character at or after a position.

    s: the text.
    c: the character.
    start: first index to look at.
    returns: the index or -1.
    """
    var j = start
    while j < len(s):
        if s[j] == c:
            return j
        j += 1
    return -1

def inline(s: str) -> str:
    """Convert inline content.

    s: the raw text.
    returns: HTML.
    """
    var bufs: list[str] = [""]
    var kinds: list[int] = [0]
    var i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\\' and i + 1 < n and "\\`*[]()#-.>".contains(str(s[i + 1])):
            bufs[len(bufs) - 1] = bufs[len(bufs) - 1] + esc(s[i + 1])
            i += 2
            continue
        if c == '`':
            j = find_from(s, '`', i + 1)
            if j >= 0:
                bufs[len(bufs) - 1] = bufs[len(bufs) - 1] + "<code>" + esc_str(s[i + 1:j]) + "</code>"
                i = j + 1
                continue
        if c == '[':
            j = find_from(s, ']', i + 1)
            if j >= 0 and j + 1 < n and s[j + 1] == '(':
                k = find_from(s, ')', j + 2)
                if k >= 0 and k > j + 2:
                    url = s[j + 2:k]
                    if not url.contains(" "):
                        bufs[len(bufs) - 1] = bufs[len(bufs) - 1] + "<a href=\"" + esc_str(url) + "\">" + inline(s[i + 1:j]) + "</a>"
                        i = k + 1
                        continue
        if c == '*':
            var r = 0
            while i + r < n and s[i + r] == '*':
                r += 1
            i += r
            while r > 0:
                top = kinds[len(kinds) - 1]
                if top == 1 and r != 2:
                    inner = bufs[len(bufs) - 1]
                    bufs.pop()
                    kinds.pop()
                    bufs[len(bufs) - 1] = bufs[len(bufs) - 1] + "<em>" + inner + "</em>"
                    r -= 1
                elif top == 2 and r >= 2:
                    inner = bufs[len(bufs) - 1]
                    bufs.pop()
                    kinds.pop()
                    bufs[len(bufs) - 1] = bufs[len(bufs) - 1] + "<strong>" + inner + "</strong>"
                    r -= 2
                elif r >= 2:
                    bufs.append("")
                    kinds.append(2)
                    r -= 2
                else:
                    bufs.append("")
                    kinds.append(1)
                    r -= 1
            continue
        bufs[len(bufs) - 1] = bufs[len(bufs) - 1] + esc(c)
        i += 1
    while len(bufs) > 1:
        inner = bufs[len(bufs) - 1]
        top = kinds[len(kinds) - 1]
        bufs.pop()
        kinds.pop()
        mark = "**" if top == 2 else "*"
        bufs[len(bufs) - 1] = bufs[len(bufs) - 1] + mark + inner
    return bufs[0]

def is_digit(c: char) -> bool:
    """Tell whether a character is a decimal digit.

    c: the character.
    returns: true for 0-9.
    """
    return c >= '0' and c <= '9'

def parse_item(line: str) -> (bool, int, bool, int, str):
    """Parse a line as a list item.

    line: the line.
    returns: (is item, indent, ordered, number, text).
    """
    n = len(line)
    var w = 0
    while w < n and line[w] == ' ':
        w += 1
    if w < n and line[w] == '-' and w + 1 < n and line[w + 1] == ' ':
        return (true, w, false, 0, line[w + 2:].trim())
    var d = 0
    var num = 0
    while w + d < n and is_digit(line[w + d]):
        num = num * 10 + (int(line[w + d]) - 48)
        d += 1
        if d > 9:
            break
    if d >= 1 and d <= 9 and w + d + 1 < n and line[w + d] == '.' and line[w + d + 1] == ' ':
        return (true, w, true, num, line[w + d + 2:].trim())
    return (false, 0, false, 0, "")

def kind(line: str) -> int:
    """Classify a line outside a code block.

    line: the line.
    returns: the kind number 1 to 7.
    """
    if line.trim() == "":
        return 1
    if line.starts_with("~~~"):
        return 2
    if line.starts_with(">"):
        return 3
    var h = 0
    while h < len(line) and line[h] == '#':
        h += 1
    if h >= 1 and h <= 6 and h < len(line) and line[h] == ' ':
        return 4
    if len(line) >= 3:
        var all_dash = true
        for c in line:
            if c != '-':
                all_dash = false
        if all_dash:
            return 5
    if parse_item(line)[0]:
        return 6
    return 7

def close_list(types: var list[bool]) -> str:
    """Close the innermost list.

    types: the stack of list types (true = ordered).
    returns: the closing HTML.
    """
    t = types[len(types) - 1]
    types.pop()
    return "</li>\n</ol>\n" if t else "</li>\n</ul>\n"

def convert(lines: list[str]) -> str:
    """Convert a document.

    lines: its lines.
    returns: the HTML.
    """
    var out = ""
    var i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        k = kind(line)
        if k == 1:
            i += 1
        elif k == 2:
            info = line[3:].trim()
            if info == "":
                out += "<pre><code>"
            else:
                out += "<pre><code class=\"language-" + esc_str(info) + "\">"
            i += 1
            while i < n and lines[i] != "~~~":
                out += esc_str(lines[i]) + "\n"
                i += 1
            if i < n:
                i += 1
            out += "</code></pre>\n"
        elif k == 3:
            var inner: list[str] = []
            while i < n and lines[i].starts_with(">"):
                var rest = lines[i][1:]
                if len(rest) > 0 and rest[0] == ' ':
                    rest = rest[1:]
                inner.append(rest)
                i += 1
            out += "<blockquote>\n" + convert(inner) + "</blockquote>\n"
        elif k == 4:
            var h = 0
            while line[h] == '#':
                h += 1
            out += f"<h{h}>" + inline(line[h + 1:].trim()) + f"</h{h}>\n"
            i += 1
        elif k == 5:
            out += "<hr>\n"
            i += 1
        elif k == 6:
            var types: list[bool] = []
            var states: list[int] = []
            while i < n and kind(lines[i]) == 6:
                it = parse_item(lines[i])
                d = len(types)
                lev = min(it[1] / 2, d)
                while len(types) > lev + 1:
                    out += close_list(types)
                    states.pop()
                if len(types) == lev + 1 and types[len(types) - 1] != it[2]:
                    out += close_list(types)
                    states.pop()
                if len(types) == lev:
                    if len(types) > 0 and states[len(states) - 1] == 1:
                        out += "\n"
                        states[len(states) - 1] = 2
                    if not it[2]:
                        out += "<ul>\n"
                    elif it[3] == 1:
                        out += "<ol>\n"
                    else:
                        out += f"<ol start=\"{it[3]}\">\n"
                    types.append(it[2])
                    states.append(0)
                top = len(states) - 1
                if states[top] != 0:
                    out += "</li>\n"
                out += "<li>" + inline(it[4])
                states[top] = 1
                i += 1
            while len(types) > 0:
                out += close_list(types)
                states.pop()
        else:
            var parts: list[str] = []
            while i < n and kind(lines[i]) == 7:
                parts.append(lines[i].trim())
                i += 1
            out += "<p>" + inline("\n".join(parts)) + "</p>\n"
    return out

def main() throws IoError:
    """Read stdin and print the HTML.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    text = convert(lines)
    if len(text) > 0:
        print(text[0:len(text) - 1])
