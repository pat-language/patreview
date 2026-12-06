The bug was in code block output: I put the opening `<pre><code>` tag on its own line, so every block gained a spurious blank line. The tag, the escaped content lines (each ending in `\n`) and `</code></pre>` are now emitted as a single string. I haven't run this against the hidden tests.

```python
import sys, re

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

ESCSET = set("\\`*[]()#-.>")

def inline(s):
    stack = [("base", [])]
    i = 0
    n = len(s)
    def add(x):
        stack[-1][1].append(x)
    while i < n:
        c = s[i]
        if c == "\\" and i + 1 < n and s[i+1] in ESCSET:
            add(esc(s[i+1]))
            i += 2
        elif c == "`":
            j = s.find("`", i + 1)
            if j != -1:
                add("<code>" + esc(s[i+1:j]) + "</code>")
                i = j + 1
            else:
                add("`")
                i += 1
        elif c == "[":
            j = s.find("]", i + 1)
            ok = False
            if j != -1 and j + 1 < n and s[j+1] == "(":
                k = s.find(")", j + 2)
                if k != -1:
                    url = s[j+2:k]
                    if len(url) >= 1 and " " not in url:
                        ok = True
            if ok:
                add('<a href="' + esc(url) + '">' + inline(s[i+1:j]) + "</a>")
                i = k + 1
            else:
                add("[")
                i += 1
        elif c == "*":
            j = i
            while j < n and s[j] == "*":
                j += 1
            r = j - i
            while r > 0:
                top = stack[-1][0]
                if top == "em" and r != 2:
                    _, parts = stack.pop()
                    add("<em>" + "".join(parts) + "</em>")
                    r -= 1
                elif top == "strong" and r >= 2:
                    _, parts = stack.pop()
                    add("<strong>" + "".join(parts) + "</strong>")
                    r -= 2
                elif r >= 2:
                    stack.append(("strong", []))
                    r -= 2
                else:
                    stack.append(("em", []))
                    r -= 1
            i = j
        else:
            add(esc(c))
            i += 1
    while len(stack) > 1:
        kind_, parts = stack.pop()
        add(("**" if kind_ == "strong" else "*") + "".join(parts))
    return "".join(stack[0][1])

HEAD = re.compile(r"(#{1,6}) (.*)$")
ITEM = re.compile(r" *(-|\d{1,9}\.) (.*)$")
RULE = re.compile(r"-{3,}$")

def kind(line):
    if line.strip(" ") == "":
        return "blank"
    if line.startswith("~~~"):
        return "fence"
    if line.startswith(">"):
        return "quote"
    if HEAD.match(line):
        return "heading"
    if RULE.match(line):
        return "rule"
    if ITEM.match(line):
        return "item"
    return "text"

def render_list(lst, out):
    typ, start, items = lst["type"], lst["start"], lst["items"]
    if typ == "ul":
        out.append("<ul>")
    elif start != 1:
        out.append('<ol start="%d">' % start)
    else:
        out.append("<ol>")
    for content, children in items:
        if children:
            out.append("<li>" + inline(content))
            for ch in children:
                render_list(ch, out)
            out.append("</li>")
        else:
            out.append("<li>" + inline(content) + "</li>")
    out.append("</ul>" if typ == "ul" else "</ol>")

def parse(lines, out):
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        k = kind(line)
        if k == "blank":
            i += 1
        elif k == "fence":
            info = line[3:].strip()
            i += 1
            content = []
            while i < n and lines[i] != "~~~":
                content.append(lines[i])
                i += 1
            if i < n:
                i += 1
            if info:
                head = '<pre><code class="language-%s">' % esc(info)
            else:
                head = "<pre><code>"
            out.append(head + "".join(esc(x) + "\n" for x in content) + "</code></pre>")
        elif k == "heading":
            m = HEAD.match(line)
            lv = len(m.group(1))
            out.append("<h%d>%s</h%d>" % (lv, inline(m.group(2).strip()), lv))
            i += 1
        elif k == "rule":
            out.append("<hr>")
            i += 1
        elif k == "quote":
            sub = []
            while i < n and kind(lines[i]) == "quote":
                t = lines[i][1:]
                if t.startswith(" "):
                    t = t[1:]
                sub.append(t)
                i += 1
            out.append("<blockquote>")
            parse(sub, out)
            out.append("</blockquote>")
        elif k == "item":
            stack = []
            while i < n and kind(lines[i]) == "item":
                m = ITEM.match(lines[i])
                w = len(lines[i]) - len(lines[i].lstrip(" "))
                marker = m.group(1)
                typ = "ul" if marker == "-" else "ol"
                d = len(stack)
                L = min(w // 2, d)
                while len(stack) > L + 1:
                    stack.pop()
                if len(stack) == L + 1 and stack[-1]["type"] != typ:
                    stack.pop()
                if len(stack) == L:
                    start = 1 if typ == "ul" else int(marker[:-1])
                    new = {"type": typ, "start": start, "items": []}
                    if stack:
                        stack[-1]["items"][-1][1].append(new)
                    else:
                        out.append(new)
                    stack.append(new)
                stack[-1]["items"].append((m.group(2).strip(), []))
                i += 1
        else:
            parts = []
            while i < n and kind(lines[i]) == "text":
                parts.append(lines[i].strip())
                i += 1
            out.append("<p>" + inline("\n".join(parts)) + "</p>")

def flatten(out):
    res = []
    for x in out:
        if isinstance(x, dict):
            render_list(x, res)
        else:
            res.append(x)
    return res

def main():
    data = sys.stdin.read()
    if not data:
        return
    lines = data.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    out = []
    parse(lines, out)
    res = flatten(out)
    sys.stdout.write("\n".join(res) + ("\n" if res else ""))

main()
```