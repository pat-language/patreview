import re
import sys

HEADING = re.compile(r"(#{1,6}) (.*)")
RULE = re.compile(r"-{3,}")
ITEM = re.compile(r"( *)(-|[0-9]{1,9}\.) (.*)")
ESCAPABLE = set("\\`*[]()#-.>")


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def inline(s):
    out = []    # html pieces; an unresolved opener is a list [kind, literal]
    stack = []  # indexes in out of the open emphasis openers
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s) and s[i + 1] in ESCAPABLE:
            out.append(esc(s[i + 1]))
            i += 2
        elif c == "`":
            j = s.find("`", i + 1)
            if j < 0:
                out.append("`")
                i += 1
            else:
                out.append("<code>" + esc(s[i + 1:j]) + "</code>")
                i = j + 1
        elif c == "[":
            j = s.find("]", i + 1)
            k = s.find(")", j + 2) if j >= 0 and s[j + 1:j + 2] == "(" else -1
            url = s[j + 2:k] if k >= 0 else ""
            if url and " " not in url:
                out.append('<a href="' + esc(url) + '">' + inline(s[i + 1:j]) + "</a>")
                i = k + 1
            else:
                out.append("[")
                i += 1
        elif c == "*":
            run = len(s) - i - len(s[i:].lstrip("*"))
            i += run
            while run:
                top = out[stack[-1]][0] if stack else None
                if (top == "em" and run != 2) or (top == "strong" and run >= 2):
                    out[stack.pop()] = "<" + top + ">"
                    out.append("</" + top + ">")
                    run -= 1 if top == "em" else 2
                else:
                    kind, width = ("strong", 2) if run >= 2 else ("em", 1)
                    stack.append(len(out))
                    out.append([kind, "*" * width])
                    run -= width
        else:
            out.append(esc(c))
            i += 1
    return "".join(p if isinstance(p, str) else p[1] for p in out)


def classify(line):
    if line.strip(" ") == "":
        return "blank"
    if line.startswith("~~~"):
        return "fence"
    if line.startswith(">"):
        return "quote"
    if HEADING.fullmatch(line):
        return "heading"
    if RULE.fullmatch(line):
        return "rule"
    if ITEM.fullmatch(line):
        return "item"
    return "text"


def render_list(lst, out):
    kind, start, items = lst
    attr = f' start="{start}"' if kind == "ol" and start != 1 else ""
    out.append(f"<{kind}{attr}>")
    for text, children in items:
        if not children:
            out.append(f"<li>{text}</li>")
            continue
        out.append(f"<li>{text}")
        for child in children:
            render_list(child, out)
        out.append("</li>")
    out.append(f"</{kind}>")


def lists(item_lines, out):
    roots = []
    stack = []  # open lists, outermost first: (kind, start, items)
    for line in item_lines:
        indent, marker, content = ITEM.fullmatch(line).groups()
        kind = "ul" if marker == "-" else "ol"
        level = min(len(indent) // 2, len(stack))
        del stack[level + 1:]
        if len(stack) == level + 1 and stack[-1][0] != kind:
            stack.pop()
        if len(stack) == level:
            new = (kind, int(marker[:-1]) if kind == "ol" else 0, [])
            (stack[-1][2][-1][1] if stack else roots).append(new)
            stack.append(new)
        stack[-1][2].append((inline(content.strip(" ")), []))
    for lst in roots:
        render_list(lst, out)


def blocks(lines, out):
    i = 0
    while i < len(lines):
        line = lines[i]
        kind = classify(line)
        if kind == "blank":
            i += 1
        elif kind == "fence":
            info = line[3:].strip(" ")
            j = i + 1
            while j < len(lines) and lines[j] != "~~~":
                j += 1
            code = "".join(esc(l) + "\n" for l in lines[i + 1:j])
            attr = f' class="language-{esc(info)}"' if info else ""
            out.append(f"<pre><code{attr}>{code}</code></pre>")
            i = j + 1
        elif kind == "heading":
            hashes, content = HEADING.fullmatch(line).groups()
            n = len(hashes)
            out.append(f"<h{n}>{inline(content.strip(' '))}</h{n}>")
            i += 1
        elif kind == "rule":
            out.append("<hr>")
            i += 1
        else:
            j = i
            while j < len(lines) and classify(lines[j]) == kind:
                j += 1
            group = lines[i:j]
            if kind == "quote":
                out.append("<blockquote>")
                blocks([l[2:] if l.startswith("> ") else l[1:] for l in group], out)
                out.append("</blockquote>")
            elif kind == "item":
                lists(group, out)
            else:
                out.append("<p>" + inline("\n".join(l.strip(" ") for l in group)) + "</p>")
            i = j


def main():
    lines = sys.stdin.read().split("\n")
    if lines[-1] == "":
        lines.pop()
    out = []
    blocks(lines, out)
    sys.stdout.write("".join(l + "\n" for l in out))


main()
