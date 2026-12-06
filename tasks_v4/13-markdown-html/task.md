# 13 — Markdown subset to HTML

Convert a document written in a small Markdown dialect to HTML. The dialect is defined by
the exact algorithm below, which differs from CommonMark in several places: follow this
statement, not CommonMark.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only; every
line consists of printable characters (codes 32 to 126) and may be empty. A line's text
does not include its `\n`.

## Line kinds

Outside a code block, each line has the first kind of this list that applies:

1. **blank**: empty, or only spaces;
2. **fence**: begins with three tildes `~~~`;
3. **quote**: begins with `>`;
4. **heading**: 1 to 6 `#`, then a space, then any text (possibly empty), from column 1;
5. **rule**: three or more `-` and nothing else;
6. **item**: zero or more spaces (the **indent**), a **marker**, a space, then any text
   (possibly empty), where the marker is `-` (unordered) or 1 to 9 decimal digits
   followed by `.` (ordered);
7. **text**: anything else (including `#x`, `####### x`, `  # x`, `  > x`, `-x`, `--`,
   `1.x`).

"Stripped" below means with leading and trailing spaces removed.

## Blocks

A document is a sequence of lines, read from the top; each step consumes one or more lines:

- **blank**: consumed, produces nothing.
- **fence**: opens a code block. Its **info** is the rest of the line after the three
  tildes, stripped. The following lines, taken verbatim whatever they contain, are its
  content, up to the first line that is exactly `~~~` (consumed, produces nothing),
  or up to the end of the document if there is none.
- **heading**: one line; level = the number of `#`; content = the text after the
  `#`s and the space, stripped.
- **rule**: one line.
- **quote**: the maximal run of consecutive quote lines. From each, remove the `>` and,
  if the next character is a space, that one space. The resulting lines form a document of
  their own, converted recursively by these same rules (so quotes nest; and a code block
  opened inside a quote ends, at the latest, with the quote).
- **item**: the maximal run of consecutive item lines forms lists (see below).
- **text**: the maximal run of consecutive text lines forms a paragraph whose content is
  the lines, each stripped, joined with `\n`.

A blank line or a line of another kind therefore ends a paragraph, a list or a quote
(`---` right after a text line is a rule, not a heading underline; a text line right after
an item starts a paragraph).

## Lists

The items of a run are processed in order with a stack of open lists (initially empty);
each list has a type, unordered or ordered, given by its items' markers. For an item with
indent `w` and stack depth `d` (number of open lists):

1. its level is `L = min(floor(w / 2), d)`;
2. close lists until the depth is at most `L + 1`;
3. if the depth is `L + 1` and the innermost open list has the other type, close it too;
4. if the depth is `L`, open a new list of the item's type: it is placed inside the last
   item of the innermost open list (after that item's content and its earlier nested
   lists), or, if no list is open, at the top level of the document, after the previous
   one; an ordered list records the number written in its first item's marker;
5. append the item to the innermost open list; its content is its text, stripped.

The numbers in the markers of later items do not matter.

## Inline content

Headings, paragraphs and items have inline content, converted by scanning it from left to
right with a stack of open emphasis elements, empty when the scan starts. At each position,
the first rule that applies:

1. **escape**: `\` followed by one of `` \ ` * [ ] ( ) # - . > `` produces that second
   character as an ordinary character; both are consumed. Any other `\` is an ordinary character.
2. **code span**: `` ` ``: if another `` ` `` follows somewhere later, the characters
   between it and the next `` ` `` are a code span (taken verbatim: no escapes, no emphasis, no links) and both
   backticks are consumed. Otherwise the `` ` `` is an ordinary character.
3. **link**: `[`: take the first `]` after it; it must exist and be immediately followed
   by `(`; then take the first `)` after that `(`; it must exist, and the characters
   between `(` and `)` (the URL) must be at least one and contain no space. Then the whole
   `[TEXT](URL)` is a link, TEXT being the characters between `[` and `]`. TEXT is converted
   on its own by these inline rules, with its own stack (its emphasis is independent of the
   surrounding text); the URL is taken verbatim. Otherwise
   the `[` is an ordinary character.
4. **stars**: the maximal run of `*` starting here is processed one or two stars at a
   time, using the scan's stack; while stars of the run remain, the first
   applicable of:
   1. the innermost open element is an em, and the number of remaining stars is not 2:
      one star closes it;
   2. the innermost open element is a strong, and at least 2 stars remain: two stars
      close it;
   3. at least 2 stars remain: two stars open a strong;
   4. one star opens an em.

   Every `*` is a delimiter, whatever surrounds it (spaces included). When the scan ends,
   each element still open is not an element: its opening stars are ordinary text (`*` or
   `**`), and what it contains stays as converted.
5. Anything else is an ordinary character.

Output of inline content: ordinary characters are HTML-escaped (`&` → `&amp;`,
`<` → `&lt;`, `>` → `&gt;`, `"` → `&quot;`; no other character changes); a code span is
`<code>` + its escaped characters + `</code>`; a link is `<a href="URL">TEXT</a>` with the
URL escaped; an em is `<em>…</em>`, a strong `<strong>…</strong>`. A `\n` inside a
paragraph's content is an ordinary character (it may be inside a code span or an element).

## Output

Each block is printed in document order; every printed line ends with `\n`, and nothing
is indented:

- heading: `<hN>` + inline content + `</hN>`;
- paragraph: `<p>` + inline content + `</p>` (the content's `\n`s are printed as they are);
- rule: `<hr>`;
- code block: `<pre><code>`, or `<pre><code class="language-INFO">` (INFO escaped) when the
  info is not empty, then each content line escaped and followed by `\n`, then
  `</code></pre>`. An empty code block is `<pre><code></code></pre>`;
- quote: a line `<blockquote>`, the blocks of its document, a line `</blockquote>`;
- list: a line `<ul>`, or `<ol>`, or `<ol start="N">` when the recorded number N (written
  without leading zeros) is not 1; then its items; then `</ul>` or `</ol>`. An item without
  nested lists is one line `<li>` + inline content + `</li>`. An item with nested lists is a
  line `<li>` + inline content, then the nested lists, then a line `</li>`.

The exit code is always 0.

## Examples

### Example 1

Input:
```
# Notes on *x* & `y<z>`
Plain **bold** and *em*
on two lines, [a *link*](http://e.com/?a=1&b=2).
---
- one
- two
  - nested *a*
      1. deep
  - nested *b*
3. three
04. four

> quote
> > inner
>
> - q
```

Output:
```
<h1>Notes on <em>x</em> &amp; <code>y&lt;z&gt;</code></h1>
<p>Plain <strong>bold</strong> and <em>em</em>
on two lines, <a href="http://e.com/?a=1&amp;b=2">a <em>link</em></a>.</p>
<hr>
<ul>
<li>one</li>
<li>two
<ul>
<li>nested <em>a</em>
<ol>
<li>deep</li>
</ol>
</li>
<li>nested <em>b</em></li>
</ul>
</li>
</ul>
<ol start="3">
<li>three</li>
<li>four</li>
</ol>
<blockquote>
<p>quote</p>
<blockquote>
<p>inner</p>
</blockquote>
<ul>
<li>q</li>
</ul>
</blockquote>
```

Exit code: 0

### Example 2

Input:
```
***a*** and *a **b** c* and **open *x* and 2 * 3
\*lit\* \[no](link) [sp](a b) `a\` b \` [t](u)
####### seven
  - deep first
- top
  1. ol
  - ul
~~~py
if a < b:
    print("*")
~~~
> ~~~
> unterminated <code>
after the quote
~~~
```

Output:
```
<p><strong><em>a</em></strong> and <em>a <strong>b</strong> c</em> and **open <em>x</em> and 2 * 3
*lit* [no](link) [sp](a b) <code>a\</code> b ` <a href="u">t</a>
####### seven</p>
<ul>
<li>deep first</li>
<li>top
<ol>
<li>ol</li>
</ol>
<ul>
<li>ul</li>
</ul>
</li>
</ul>
<pre><code class="language-py">if a &lt; b:
    print(&quot;*&quot;)
</code></pre>
<blockquote>
<pre><code>unterminated &lt;code&gt;
</code></pre>
</blockquote>
<p>after the quote</p>
<pre><code></code></pre>
```

Exit code: 0
