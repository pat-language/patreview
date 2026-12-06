The code-block output was wrong: the opening `<pre><code>` was emitted as its own line, and the content lines went on the lines after it. The content must follow `<pre><code>` on the same line, with each content line followed by `\n`. I now build the whole code block as one output entry. I haven't compiled or run this.

```pat
"""Convert a small Markdown dialect to HTML."""

from std.fs import read_file


def esc_char(c: char) -> str:
    """HTML-escape one character.

    c: the character.
    returns: its escaped text.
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
    """HTML-escape a string.

    s: the text.
    returns: the escaped text.
    """
    var parts: list[str] = []
    for c in s:
        parts.append(esc_char(c))
    return "".join(parts)


def is_escapable(c: char) -> bool:
    """Tell whether a backslash may escape this character.

    c: the character.
    returns: true when it can be escaped.
    """
    return "\\`*[]()#-.>".contains(str(c))


def find_char(cs: list[char], ch: char, lo: int, hi: int) -> int:
    """Find a character in a range.

    cs: the characters.
    ch: the one to find.
    lo: first index to look at.
    hi: end index, exclusive.
    returns: the index of the first match, or -1.
    """
    var i = lo
    while i < hi:
        if cs[i] == ch:
            return i
        i += 1
    return -1


def inline(cs: list[char], lo: int, hi: int) -> str:
    """Convert inline content to HTML.

    cs: the characters.
    lo: first index.
    hi: end index, exclusive.
    returns: the HTML.
    """
    var parts: list[str] = []
    var kinds: list[int] = []
    var idxs: list[int] = []
    var i = lo
    while i < hi:
        c = cs[i]
        if c == '\\' and i + 1 < hi and is_escapable(cs[i + 1]):
            parts.append(esc_char(cs[i + 1]))
            i += 2
        elif c == '`':
            j = find_char(cs, '`', i + 1, hi)
            if j >= 0:
                var buf: list[str] = []
                for k in range(i + 1, j):
                    buf.append(esc_char(cs[k]))
                parts.append("<code>" + "".join(buf) + "</code>")
                i = j + 1
            else:
                parts.append("`")
                i += 1
        elif c == '[':
            j = find_char(cs, ']', i + 1, hi)
            var ok = false
            var k = -1
            if j >= 0 and j + 1 < hi and cs[j + 1] == '(':
                k = find_char(cs, ')', j + 2, hi)
                if k > j + 2:
                    var sp = false
                    for m in range(j + 2, k):
                        if cs[m] == ' ':
                            sp = true
                    ok = not sp
            if ok:
                var ub: list[str] = []
                for m in range(j + 2, k):
                    ub.append(esc_char(cs[m]))
                parts.append('<a href="' + "".join(ub) + '">' + inline(cs, i + 1, j) + "</a>")
                i = k + 1
            else:
                parts.append("[")
                i += 1
        elif c == '*':
            var r = 0
            while i + r < hi and cs[i + r] == '*':
                r += 1
            i += r
            while r > 0:
                var top = 0
                if len(kinds) > 0:
                    top = kinds[len(kinds) - 1]
                if top == 1 and r != 2:
                    idx = idxs[len(idxs) - 1]
                    parts[idx] = "<em>"
                    parts.append("</em>")
                    kinds.pop()
                    idxs.pop()
                    r -= 1
                elif top == 2 and r >= 2:
                    idx = idxs[len(idxs) - 1]
                    parts[idx] = "<strong>"
                    parts.append("</strong>")
                    kinds.pop()
                    idxs.pop()
                    r -= 2
                elif r >= 2:
                    parts.append("")
                    idxs.append(len(parts) - 1)
                    kinds.append(2)
                    r -= 2
                else:
                    parts.append("")
                    idxs.append(len(parts) - 1)
                    kinds.append(1)
                    r -= 1
        else:
            parts.append(esc_char(c))
            i += 1
    for q in range(len(kinds)):
        parts[idxs[q]] = "**" if kinds[q] == 2 else "*"
    return "".join(parts)


def inline_str(s: str) -> str:
    """Convert a whole string as inline content.

    s: the text.
    returns: the HTML.
    """
    var cs = list(s)
    return inline(cs, 0, len(cs))


def heading_level(line: str) -> int:
    """The heading level of a line.

    line: the line.
    returns: 1 to 6, or 0 when it is not a heading.
    """
    var cs = list(line)
    var n = 0
    while n < len(cs) and cs[n] == '#':
        n += 1
    if n >= 1 and n <= 6 and n < len(cs) and cs[n] == ' ':
        return n
    return 0


def is_rule(line: str) -> bool:
    """Tell whether a line is a rule.

    line: the line.
    returns: true for three or more dashes and nothing else.
    """
    if len(line) < 3:
        return false
    for c in line:
        if c != '-':
            return false
    return true


def item_start(line: str) -> int:
    """Where the text of a list item starts.

    line: the line.
    returns: the index of the item's text, or -1 when it is not an item.
    """
    var cs = list(line)
    var n = len(cs)
    var w = 0
    while w < n and cs[w] == ' ':
        w += 1
    if w >= n:
        return -1
    if cs[w] == '-':
        if w + 1 < n and cs[w + 1] == ' ':
            return w + 2
        return -1
    var d = w
    while d < n and d - w < 10 and cs[d] >= '0' and cs[d] <= '9':
        d += 1
    if d - w < 1 or d - w > 9:
        return -1
    if d + 1 < n and cs[d] == '.' and cs[d + 1] == ' ':
        return d + 2
    return -1


def kind(line: str) -> int:
    """Classify a line.

    line: the line.
    returns: 0 blank, 1 fence, 2 quote, 3 heading, 4 rule, 5 item, 6 text.
    """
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
    if item_start(line) >= 0:
        return 5
    return 6


def close_top(ords: var list[bool], nest: var list[bool], has: var list[bool], out: var list[str]):
    """Close the innermost open list.

    ords: whether each open list is ordered.
    nest: whether each list's open item has nested lists.
    has: whether each list has an open item.
    out: the output lines.
    """
    top = len(ords) - 1
    if has[top]:
        if nest[top]:
            out.append("</li>")
        else:
            last = out[len(out) - 1]
            out[len(out) - 1] = last + "</li>"
        nest[top] = false
        has[top] = false
    out.append("</ol>" if ords[top] else "</ul>")
    ords.pop()
    nest.pop()
    has.pop()


def convert(lines: list[str], out: var list[str]):
    """Convert a document to HTML lines.

    lines: the document's lines.
    out: where the output lines go.
    """
    n = len(lines)
    var i = 0
    while i < n:
        line = lines[i]
        k = kind(line)
        if k == 0:
            i += 1
        elif k == 1:
            info = line[3:].trim()
            i += 1
            var cp: list[str] = []
            if info == "":
                cp.append("<pre><code>")
            else:
                cp.append('<pre><code class="language-' + esc_str(info) + '">')
            while i < n and lines[i] != "~~~":
                cp.append(esc_str(lines[i]) + "\n")
                i += 1
            if i < n:
                i += 1
            cp.append("</code></pre>")
            out.append("".join(cp))
        elif k == 2:
            var sub: list[str] = []
            while i < n and kind(lines[i]) == 2:
                var t = lines[i][1:]
                if t.starts_with(" "):
                    t = t[1:]
                sub.append(t)
                i += 1
            out.append("<blockquote>")
            convert(sub, out)
            out.append("</blockquote>")
        elif k == 3:
            lv = heading_level(line)
            content = line[lv + 1:].trim()
            out.append(f"<h{lv}>" + inline_str(content) + f"</h{lv}>")
            i += 1
        elif k == 4:
            out.append("<hr>")
            i += 1
        elif k == 5:
            var ords: list[bool] = []
            var nest: list[bool] = []
            var has: list[bool] = []
            while i < n and kind(lines[i]) == 5:
                l = lines[i]
                ts = item_start(l)
                var w = 0
                while l[w] == ' ':
                    w += 1
                isord = l[w] != '-'
                text = l[ts:].trim()
                var lev = w / 2
                if lev > len(ords):
                    lev = len(ords)
                while len(ords) > lev + 1:
                    close_top(ords, nest, has, out)
                if len(ords) == lev + 1 and ords[len(ords) - 1] != isord:
                    close_top(ords, nest, has, out)
                if len(ords) == lev:
                    if lev > 0:
                        nest[lev - 1] = true
                    if isord:
                        num = l[w:ts - 2].parse_int().unwrap()
                        if num == 1:
                            out.append("<ol>")
                        else:
                            out.append('<ol start="' + f"{num}" + '">')
                    else:
                        out.append("<ul>")
                    ords.append(isord)
                    nest.append(false)
                    has.append(false)
                top = len(ords) - 1
                if has[top]:
                    if nest[top]:
                        out.append("</li>")
                    else:
                        last = out[len(out) - 1]
                        out[len(out) - 1] = last + "</li>"
                    nest[top] = false
                out.append("<li>" + inline_str(text))
                has[top] = true
                i += 1
            while len(ords) > 0:
                close_top(ords, nest, has, out)
        else:
            var ps: list[str] = []
            while i < n and kind(lines[i]) == 6:
                ps.append(lines[i].trim())
                i += 1
            out.append("<p>" + inline_str("\n".join(ps)) + "</p>")


def main():
    """Read Markdown from stdin and print HTML."""
    text = read_file("/dev/stdin").unwrap()
    var lines = text.split("\n")
    if len(lines) > 0 and lines[len(lines) - 1] == "":
        lines.pop()
    var out: list[str] = []
    convert(lines, out)
    if len(out) > 0:
        print("\n".join(out))
```