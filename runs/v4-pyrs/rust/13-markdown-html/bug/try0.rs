use std::io::*;

fn esc(c: u8, o: &mut String) {
    match c {
        b'&' => o.push_str("&amp;"),
        b'<' => o.push_str("&lt;"),
        b'>' => o.push_str("&gt;"),
        b'"' => o.push_str("&quot;"),
        _ => o.push(c as char),
    }
}
fn esc_s(s: &str) -> String {
    let mut o = String::new();
    for &c in s.as_bytes() {
        esc(c, &mut o);
    }
    o
}

fn inline(s: &[u8]) -> String {
    let n = s.len();
    let mut bufs: Vec<String> = vec![String::new()];
    let mut kinds: Vec<bool> = vec![];
    let mut i = 0;
    while i < n {
        let c = s[i];
        if c == b'\\' && i + 1 < n && b"\\`*[]()#-.>".contains(&s[i + 1]) {
            esc(s[i + 1], bufs.last_mut().unwrap());
            i += 2;
            continue;
        }
        if c == b'`' {
            if let Some(p) = s[i + 1..].iter().position(|&x| x == b'`') {
                let e = i + 1 + p;
                let b = bufs.last_mut().unwrap();
                b.push_str("<code>");
                for &x in &s[i + 1..e] {
                    esc(x, b);
                }
                b.push_str("</code>");
                i = e + 1;
                continue;
            }
        }
        if c == b'[' {
            if let Some(p) = s[i + 1..].iter().position(|&x| x == b']') {
                let rb = i + 1 + p;
                if rb + 1 < n && s[rb + 1] == b'(' {
                    if let Some(q) = s[rb + 2..].iter().position(|&x| x == b')') {
                        let re = rb + 2 + q;
                        let url = &s[rb + 2..re];
                        if !url.is_empty() && !url.contains(&b' ') {
                            let t = inline(&s[i + 1..rb]);
                            let b = bufs.last_mut().unwrap();
                            b.push_str("<a href=\"");
                            for &x in url {
                                esc(x, b);
                            }
                            b.push_str("\">");
                            b.push_str(&t);
                            b.push_str("</a>");
                            i = re + 1;
                            continue;
                        }
                    }
                }
            }
        }
        if c == b'*' {
            let mut r = 0;
            while i + r < n && s[i + r] == b'*' {
                r += 1;
            }
            i += r;
            let mut k = r;
            while k > 0 {
                let top = kinds.last().copied();
                if top == Some(false) && k != 2 {
                    let b = bufs.pop().unwrap();
                    kinds.pop();
                    bufs.last_mut().unwrap().push_str(&format!("<em>{}</em>", b));
                    k -= 1;
                } else if top == Some(true) && k >= 2 {
                    let b = bufs.pop().unwrap();
                    kinds.pop();
                    bufs.last_mut().unwrap().push_str(&format!("<strong>{}</strong>", b));
                    k -= 2;
                } else if k >= 2 {
                    kinds.push(true);
                    bufs.push(String::new());
                    k -= 2;
                } else {
                    kinds.push(false);
                    bufs.push(String::new());
                    k -= 1;
                }
            }
            continue;
        }
        esc(c, bufs.last_mut().unwrap());
        i += 1;
    }
    while let Some(k) = kinds.pop() {
        let b = bufs.pop().unwrap();
        let p = bufs.last_mut().unwrap();
        p.push_str(if k { "**" } else { "*" });
        p.push_str(&b);
    }
    bufs.pop().unwrap()
}

fn parse_item(l: &str) -> Option<(usize, bool, u64, String)> {
    let b = l.as_bytes();
    let w = b.iter().take_while(|&&c| c == b' ').count();
    let r = &b[w..];
    if r.len() >= 2 && r[0] == b'-' && r[1] == b' ' {
        return Some((w, false, 0, l[w + 2..].trim_matches(' ').to_string()));
    }
    let d = r.iter().take_while(|c| c.is_ascii_digit()).count();
    if d >= 1 && d <= 9 && r.len() > d + 1 && r[d] == b'.' && r[d + 1] == b' ' {
        let num: u64 = l[w..w + d].parse().unwrap();
        return Some((w, true, num, l[w + d + 2..].trim_matches(' ').to_string()));
    }
    None
}

#[derive(PartialEq, Clone, Copy)]
enum K {
    Blank,
    Fence,
    Quote,
    Heading,
    Rule,
    Item,
    Text,
}

fn classify(l: &str) -> K {
    let b = l.as_bytes();
    if b.iter().all(|&c| c == b' ') {
        return K::Blank;
    }
    if l.starts_with("~~~") {
        return K::Fence;
    }
    if b[0] == b'>' {
        return K::Quote;
    }
    let h = b.iter().take_while(|&&c| c == b'#').count();
    if h >= 1 && h <= 6 && b.len() > h && b[h] == b' ' {
        return K::Heading;
    }
    if b.len() >= 3 && b.iter().all(|&c| c == b'-') {
        return K::Rule;
    }
    if parse_item(l).is_some() {
        return K::Item;
    }
    K::Text
}

struct List {
    ordered: bool,
    start: u64,
    items: Vec<(String, Vec<usize>)>,
}

fn render(arena: &Vec<List>, id: usize, out: &mut String) {
    let l = &arena[id];
    if !l.ordered {
        out.push_str("<ul>\n");
    } else if l.start != 1 {
        out.push_str(&format!("<ol start=\"{}\">\n", l.start));
    } else {
        out.push_str("<ol>\n");
    }
    for (t, ch) in &l.items {
        out.push_str("<li>");
        out.push_str(&inline(t.as_bytes()));
        if ch.is_empty() {
            out.push_str("</li>\n");
        } else {
            out.push('\n');
            for &c in ch {
                render(arena, c, out);
            }
            out.push_str("</li>\n");
        }
    }
    out.push_str(if l.ordered { "</ol>\n" } else { "</ul>\n" });
}

fn parse(lines: &[String]) -> String {
    let mut out = String::new();
    let mut i = 0;
    let n = lines.len();
    while i < n {
        let l = &lines[i];
        match classify(l) {
            K::Blank => i += 1,
            K::Fence => {
                let info = l[3..].trim_matches(' ');
                if info.is_empty() {
                    out.push_str("<pre><code>");
                } else {
                    out.push_str(&format!("<pre><code class=\"language-{}\">", esc_s(info)));
                }
                i += 1;
                while i < n && lines[i] != "~~~" {
                    out.push_str(&esc_s(&lines[i]));
                    out.push('\n');
                    i += 1;
                }
                if i < n {
                    i += 1;
                }
                out.push_str("</code></pre>\n");
            }
            K::Quote => {
                let mut sub = vec![];
                while i < n && classify(&lines[i]) == K::Quote {
                    let r = &lines[i][1..];
                    let r = if r.starts_with(' ') { &r[1..] } else { r };
                    sub.push(r.to_string());
                    i += 1;
                }
                out.push_str("<blockquote>\n");
                out.push_str(&parse(&sub));
                out.push_str("</blockquote>\n");
            }
            K::Heading => {
                let h = l.bytes().take_while(|&c| c == b'#').count();
                let t = l[h + 1..].trim_matches(' ');
                out.push_str(&format!("<h{}>{}</h{}>\n", h, inline(t.as_bytes()), h));
                i += 1;
            }
            K::Rule => {
                out.push_str("<hr>\n");
                i += 1;
            }
            K::Item => {
                let mut arena: Vec<List> = vec![];
                let mut top: Vec<usize> = vec![];
                let mut stack: Vec<usize> = vec![];
                while i < n && classify(&lines[i]) == K::Item {
                    let (w, ord, num, text) = parse_item(&lines[i]).unwrap();
                    i += 1;
                    let l = std::cmp::min(w / 2, stack.len());
                    while stack.len() > l + 1 {
                        stack.pop();
                    }
                    if stack.len() == l + 1 && arena[*stack.last().unwrap()].ordered != ord {
                        stack.pop();
                    }
                    if stack.len() == l {
                        let id = arena.len();
                        arena.push(List { ordered: ord, start: num, items: vec![] });
                        if let Some(&p) = stack.last() {
                            arena[p].items.last_mut().unwrap().1.push(id);
                        } else {
                            top.push(id);
                        }
                        stack.push(id);
                    }
                    let t = *stack.last().unwrap();
                    arena[t].items.push((text, vec![]));
                    if ord {
                        arena[t].start = num;
                    }
                }
                for id in top {
                    render(&arena, id, &mut out);
                }
            }
            K::Text => {
                let mut parts = vec![];
                while i < n && classify(&lines[i]) == K::Text {
                    parts.push(lines[i].trim_matches(' ').to_string());
                    i += 1;
                }
                let c = parts.join("\n");
                out.push_str(&format!("<p>{}</p>\n", inline(c.as_bytes())));
            }
        }
    }
    out
}

fn main() {
    let mut s = String::new();
    stdin().read_to_string(&mut s).unwrap();
    let lines: Vec<String> = s.split('\n').map(|x| x.to_string()).collect();
    let mut lines = lines;
    if let Some(l) = lines.last() {
        if l.is_empty() {
            lines.pop();
        }
    }
    let o = parse(&lines);
    stdout().write_all(o.as_bytes()).unwrap();
}
