```rust
use std::io::*;

struct Tk {
    kind: u8, // 0 line comment, 1 block comment, 2 string, 3 keyword, 4 ident, 5 int, 6 op
    text: String,
    sl: usize,
    el: usize,
    post: bool,
    unary: bool,
}

fn main() {
    let mut inp = String::new();
    stdin().read_to_string(&mut inp).unwrap();
    let b = inp.as_bytes();
    let n = b.len();
    let mut i = 0;
    let (mut line, mut col) = (1usize, 1usize);
    let mut toks: Vec<Tk> = Vec::new();
    let mut stack: Vec<(u8, usize, usize)> = Vec::new();
    let ops2 = ["==", "!=", "<=", ">=", "&&", "||", "++", "--", "+=", "-=", "*=", "/=", "%=", "<<", ">>", "->"];
    let ops1 = b"+-*/%=<>!&|^~?:.()[]{};,";
    let kws = ["if", "else", "while", "for", "do", "return", "switch", "case"];
    macro_rules! err {
        ($l:expr, $c:expr, $m:expr) => {{
            println!("error at {}:{}: {}", $l, $c, $m);
            std::process::exit(1);
        }};
    }
    while i < n {
        let c = b[i];
        if c == b' ' {
            i += 1;
            col += 1;
            continue;
        }
        if c == b'\n' {
            i += 1;
            line += 1;
            col = 1;
            continue;
        }
        let (sl, sc) = (line, col);
        let start = i;
        let kind;
        if c == b'/' && i + 1 < n && b[i + 1] == b'/' {
            while i < n && b[i] != b'\n' {
                i += 1;
                col += 1;
            }
            kind = 0;
        } else if c == b'/' && i + 1 < n && b[i + 1] == b'*' {
            i += 2;
            col += 2;
            let mut ok = false;
            while i < n {
                if b[i] == b'*' && i + 1 < n && b[i + 1] == b'/' {
                    i += 2;
                    col += 2;
                    ok = true;
                    break;
                }
                if b[i] == b'\n' {
                    line += 1;
                    col = 1;
                } else {
                    col += 1;
                }
                i += 1;
            }
            if !ok {
                err!(sl, sc, "unterminated comment");
            }
            kind = 1;
        } else if c == b'"' {
            i += 1;
            col += 1;
            let mut ok = false;
            while i < n {
                if b[i] == b'\n' {
                    break;
                }
                if b[i] == b'\\' {
                    if i + 1 >= n || b[i + 1] == b'\n' {
                        break;
                    }
                    i += 2;
                    col += 2;
                    continue;
                }
                if b[i] == b'"' {
                    i += 1;
                    col += 1;
                    ok = true;
                    break;
                }
                i += 1;
                col += 1;
            }
            if !ok {
                err!(sl, sc, "unterminated string");
            }
            kind = 2;
        } else if c.is_ascii_alphabetic() || c == b'_' {
            while i < n && (b[i].is_ascii_alphanumeric() || b[i] == b'_') {
                i += 1;
                col += 1;
            }
            kind = if kws.contains(&&inp[start..i]) { 3 } else { 4 };
        } else if c.is_ascii_digit() {
            while i < n && b[i].is_ascii_digit() {
                i += 1;
                col += 1;
            }
            kind = 5;
        } else {
            let mut len = 0;
            if i + 1 < n && ops2.contains(&&inp[i..i + 2]) {
                len = 2;
            } else if ops1.contains(&c) {
                len = 1;
            }
            if len == 0 {
                err!(sl, sc, format!("unexpected character '{}'", c as char));
            }
            if len == 1 {
                match c {
                    b'(' | b'[' | b'{' => stack.push((c, sl, sc)),
                    b')' | b']' | b'}' => {
                        let want = match c {
                            b')' => b'(',
                            b']' => b'[',
                            _ => b'{',
                        };
                        match stack.last() {
                            Some(&(o, _, _)) if o == want => {
                                stack.pop();
                            }
                            _ => err!(sl, sc, format!("unexpected '{}'", c as char)),
                        }
                    }
                    _ => {}
                }
            }
            i += len;
            col += len;
            kind = 6;
        }
        toks.push(Tk { kind, text: inp[start..i].to_string(), sl, el: line, post: false, unary: false });
    }
    if let Some(&(o, l, c)) = stack.last() {
        err!(l, c, format!("unclosed '{}'", o as char));
    }
    // classify
    let mut prev_end = false;
    let mut have_prev = false;
    for t in toks.iter_mut() {
        if t.kind <= 1 {
            continue;
        }
        let s = t.text.as_str();
        let is_op = t.kind == 6;
        let mut oe = matches!(t.kind, 2 | 4 | 5);
        if is_op {
            if s == "++" || s == "--" {
                if have_prev && prev_end {
                    t.post = true;
                    oe = true;
                } else {
                    t.unary = true;
                }
            } else if s == "+" || s == "-" || s == "*" || s == "&" {
                t.unary = !(have_prev && prev_end);
            } else if s == "!" || s == "~" {
                t.unary = true;
            } else if s == ")" || s == "]" {
                oe = true;
            }
        }
        prev_end = oe;
        have_prev = true;
    }
    // layout
    let mut out = String::new();
    let mut depth: usize = 0;
    let mut brk = true;
    let mut has_line = false;
    let mut last: usize = 0;
    let mut st: Vec<u8> = Vec::new();
    for k in 0..toks.len() {
        let t = &toks[k];
        let is_op = t.kind == 6;
        let s = t.text.as_str();
        let new_line;
        if t.kind <= 1 {
            let trailing = k > 0 && toks[k - 1].el == t.sl;
            new_line = !trailing;
            // placement below
            place(&mut out, &mut has_line, &mut last, &toks, k, new_line, depth);
            if t.kind == 0 || !trailing {
                brk = true;
            }
        } else {
            if is_op && s == "}" {
                depth = depth.saturating_sub(1);
            }
            new_line = (is_op && s == "}") || brk || k == 0;
            place(&mut out, &mut has_line, &mut last, &toks, k, new_line, depth);
            brk = false;
            if is_op {
                match s {
                    "(" | "[" | "{" => st.push(s.as_bytes()[0]),
                    ")" | "]" | "}" => {
                        st.pop();
                    }
                    _ => {}
                }
                if s == "{" {
                    depth += 1;
                    brk = true;
                } else if s == ";" {
                    let top = st.last().copied();
                    if !(top == Some(b'(') || top == Some(b'[')) {
                        brk = true;
                    }
                } else if s == "}" {
                    let mut set = true;
                    if k + 1 < toks.len() {
                        let nx = &toks[k + 1];
                        if (nx.kind == 3 && nx.text == "else")
                            || (nx.kind == 6 && (nx.text == ";" || nx.text == "," || nx.text == ")"))
                        {
                            set = false;
                        }
                    }
                    if set {
                        brk = true;
                    }
                }
            }
        }
    }
    if has_line {
        out.push('\n');
    }
    print!("{}", out);
}

fn place(out: &mut String, has_line: &mut bool, last: &mut usize, toks: &Vec<Tk>, k: usize, new_line: bool, depth: usize) {
    let t = &toks[k];
    if new_line {
        if *has_line {
            out.push('\n');
        }
        for _ in 0..depth * 4 {
            out.push(' ');
        }
        *has_line = true;
    } else {
        let p = &toks[*last];
        let mut space = true;
        if p.kind > 1 && t.kind > 1 {
            let tt = t.kind == 6;
            let pp = p.kind == 6;
            let ts = t.text.as_str();
            let ps = p.text.as_str();
            if tt && (matches!(ts, ";" | "," | ")" | "]" | "." | "->") || t.post) {
                space = false;
            }
            if pp && (matches!(ps, "(" | "[" | "." | "->") || p.unary) {
                space = false;
            }
            if tt && (ts == "(" || ts == "[") && (p.kind == 4 || (pp && (ps == ")" || ps == "]"))) {
                space = false;
            }
        }
        if space {
            out.push(' ');
        }
    }
    out.push_str(&t.text);
    *last = k;
}
```