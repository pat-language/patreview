```pat
"""Convert a small Markdown dialect to HTML."""

def esc_char(c: char) -> str:
    """Escape one char for HTML."""
    if c == '&':
        return "&amp;"
    if c == '<':
        return "&lt;"
    if c == '>':
        return "&gt;"
    if c == '"':
        return "&quot;"
    return str(c)

def esc(s: str) -> str:
    """Escape a string for HTML."""
    var out = ""
    for c in s:
        out += esc_char(c)
    return out

def esc_ok(c: char) -> bool:
    """Whether a backslash may escape this char."""
    return "\\`*[]()#-.>".find(str(c)) >= 0

def chars_to_str(cs: list[char], a: int, b: int) -> str:
    """Build a string from cs[a..b)."""
    var out = ""
    for j in range(a, b):
        out += str(cs[j])
    return out

def inline(s: str) -> str:
    """Convert inline content to HTML."""
    cs = list(s)
    n = len(cs)
    var out: list[str] = []
    var kinds: list[int] = []
    var idxs: list[int] = []
    var i = 0
    while i < n:
        c = cs[i]
        if c == '\\' and i + 1 < n and esc_ok(cs[i + 1]):
            out.append(esc_char(cs[i + 1]))
            i += 2
            continue
        if c == '`':
            var j = i + 1
            while j < n and cs[j] != '`':
                j += 1
            if j < n:
                out.append("<code>" + esc(chars_to_str(cs, i + 1, j)) + "</code>")
                i = j + 1
                continue
        if c == '[':
            var j = i + 1
            while j < n and cs[j] != ']':
                j += 1
            if j + 1 < n and cs[j + 1] == '(':
                var k = j + 2
                while k < n and cs[k] != ')':
                    k += 1
                if k < n and k > j + 2:
                    url = chars_to_str(cs, j + 2, k)
                    if url.find(" ") < 0:
                        txt = inline(chars_to_str(cs, i + 1, j))
                        out.append("<a href=\"" + esc(url) + "\">" + txt + "</a>")
                        i = k + 1
                        continue
        if c == '*':
            var cnt = 0
            while i < n and cs[i] == '*':
                cnt += 1
                i += 1
            while cnt > 0:
                top = len(kinds) - 1
                if top >= 0 and kinds[top] == 1 and cnt != 2:
                    out[idxs[top]] = "<em>"
                    out.append("</em>")
                    kinds.pop()
                    idxs.pop()
                    cnt -= 1
                elif top >= 0 and kinds[top] == 2 and cnt >= 2:
                    out[idxs[top]] = "<strong>"
                    out.append("</strong>")
                    kinds.pop()
                    idxs.pop()
                    cnt -= 2
                elif cnt >= 2:
                    out.append("")
                    kinds.append(2)
                    idxs.append(len(out) - 1)
                    cnt -= 2
                else:
                    out.append("")
                    kinds.append(1)
                    idxs.append(len(out) - 1)
                    cnt -= 1
            continue
        out.append(esc_char(c))
        i += 1
    for t in range(len(kinds)):
        if kinds[t] == 1:
            out[idxs[t]] = "*"
        else:
            out[idxs[t]] = "**"
    return "".join(out)

def heading_level(line: str) -> int:
    """Heading level of a line, 0 if not a heading."""
    var h = 0
    while h < len(line) and line[h] == '#':
        h += 1
    if h >= 1 and h <= 6 and h < len(line) and line[h] == ' ':
        return h
    return 0

def is_rule(line: str) -> bool:
    """Whether the line is a rule."""
    if len(line) < 3:
        return false
    for c in line:
        if c != '-':
            return false
    return true

def item_parse(line: str) -> (int, int, int, int, str):
    """Parse an item line: (ok, indent, ordered, number, text)."""
    n = len(line)
    var w = 0
    while w < n and line[w] == ' ':
        w += 1
    if w < n and line[w] == '-':
        if w + 1 < n and line[w + 1] == ' ':
            return (1, w, 0, 0, line[w + 2:].trim())
        return (0, 0, 0, 0, "")
    var p = w
    var num = 0
    while p < n and line[p] >= '0' and line[p] <= '9':
        if p - w < 9:
            num = num * 10 + int(line[p]) - 48
        p += 1
    cnt = p - w
    if cnt >= 1 and cnt <= 9 and p + 1 < n and line[p] == '.' and line[p + 1] == ' ':
        return (1, w, 1, num, line[p + 2:].trim())
    return (0, 0, 0, 0, "")

def line_kind(line: str) -> int:
    """Kind of a line outside a code block."""
    if line.trim() == "":
        return 0
    if line.starts_with("~~~"):
        return 1
    if line.starts_with(">"):
        return 2
    if heading_level(line) > 0:
        return 3
    if is_rule(line):
        return 4
    info = item_parse(line)
    if info[0] == 1:
        return 5
    return 6

def close_tag(t: int) -> str:
    """Closing text for a list of type t."""
    if t == 1:
        return "</li>\n</ol>\n"
    return "</li>\n</ul>\n"

def render_items(items: list[str]) -> str:
    """Render a run of item lines as lists."""
    var out = ""
    var types: list[int] = []
    var flags: list[int] = []
    var cnts: list[int] = []
    for line in items:
        info = item_parse(line)
        w = info[1]
        ordered = info[2]
        num = info[3]
        var lv = w / 2
        if lv > len(types):
            lv = len(types)
        while len(types) > lv + 1:
            out += close_tag(types[len(types) - 1])
            types.pop()
            flags.pop()
            cnts.pop()
        if len(types) == lv + 1 and types[len(types) - 1] != ordered:
            out += close_tag(types[len(types) - 1])
            types.pop()
            flags.pop()
            cnts.pop()
        if len(types) == lv:
            if len(types) > 0:
                tp = len(types) - 1
                if flags[tp] == 0:
                    out += "\n"
                    flags[tp] = 1
            if ordered == 1:
                if num != 1:
                    out += f"<ol start=\"{num}\">\n"
                else:
                    out += "<ol>\n"
            else:
                out += "<ul>\n"
            types.append(ordered)
            flags.append(0)
            cnts.append(0)
        top = len(types) - 1
        if cnts[top] > 0:
            out += "</li>\n"
        cnts[top] += 1
        flags[top] = 0
        out += "<li>" + inline(info[4])
    while len(types) > 0:
        out += close_tag(types[len(types) - 1])
        types.pop()
        flags.pop()
        cnts.pop()
    return out

def render(lines: list[str]) -> str:
    """Render a document to HTML text."""
    var out = ""
    n = len(lines)
    var i = 0
    while i < n:
        line = lines[i]
        k = line_kind(line)
        if k == 0:
            i += 1
        elif k == 1:
            info = line[3:].trim()
            i += 1
            if info == "":
                out += "<pre><code>"
            else:
                out += "<pre><code class=\"language-" + esc(info) + "\">"
            while i < n and lines[i] != "~~~":
                out += esc(lines[i]) + "\n"
                i += 1
            if i < n:
                i += 1
            out += "</code></pre>\n"
        elif k == 3:
            h = heading_level(line)
            content = line[h + 1:].trim()
            out += f"<h{h}>" + inline(content) + f"</h{h}>\n"
            i += 1
        elif k == 4:
            out += "<hr>\n"
            i += 1
        elif k == 2:
            var inner: list[str] = []
            while i < n and line_kind(lines[i]) == 2:
                var s = lines[i][1:]
                if s.starts_with(" "):
                    s = s[1:]
                inner.append(s)
                i += 1
            out += "<blockquote>\n" + render(inner) + "</blockquote>\n"
        elif k == 5:
            var run: list[str] = []
            while i < n and line_kind(lines[i]) == 5:
                run.append(lines[i])
                i += 1
            out += render_items(run)
        else:
            var parts: list[str] = []
            while i < n and line_kind(lines[i]) == 6:
                parts.append(lines[i].trim())
                i += 1
            out += "<p>" + inline("\n".join(parts)) + "</p>\n"
    return out

def main() throws IoError:
    """Read stdin and print the HTML.

    throws IoError: stdin cannot be read.
    """
    lines = open("/dev/stdin", "r")?.lines()?
    out = render(lines)
    if len(out) > 0:
        print(out[0:len(out) - 1])
```