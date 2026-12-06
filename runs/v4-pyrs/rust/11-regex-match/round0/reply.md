```rust
use std::io::*;

enum N {
    Empty,
    Set(Vec<bool>),
    Bol,
    Eol,
    Cat(Vec<N>),
    Alt(Vec<N>),
    Star(Box<N>),
    Plus(Box<N>),
    Quest(Box<N>),
}

type R<T> = std::result::Result<T, (usize, &'static str)>;

const ESC: &[u8] = b"\\.[]()*+?|^$-";

struct P<'a> {
    s: &'a [u8],
    i: usize,
}

impl<'a> P<'a> {
    fn alt(&mut self, depth: usize) -> R<N> {
        let mut alts = Vec::new();
        loop {
            alts.push(self.branch(depth)?);
            if self.i < self.s.len() && self.s[self.i] == b'|' {
                self.i += 1;
                continue;
            }
            break;
        }
        if alts.len() == 1 {
            Ok(alts.pop().unwrap())
        } else {
            Ok(N::Alt(alts))
        }
    }
    fn esc(&mut self) -> R<u8> {
        // at backslash
        let p = self.i;
        if p + 1 >= self.s.len() {
            return Err((p + 1, "trailing backslash"));
        }
        let c = self.s[p + 1];
        if !ESC.contains(&c) {
            return Err((p + 1, "bad escape"));
        }
        self.i += 2;
        Ok(c)
    }
    fn branch(&mut self, depth: usize) -> R<N> {
        let mut v = Vec::new();
        loop {
            if self.i >= self.s.len() {
                break;
            }
            let c = self.s[self.i];
            if c == b'|' {
                break;
            }
            if c == b')' {
                if depth == 0 {
                    return Err((self.i + 1, "unmatched )"));
                }
                break;
            }
            if c == b'*' || c == b'+' || c == b'?' {
                return Err((self.i + 1, "nothing to repeat"));
            }
            if c == b'^' {
                self.i += 1;
                v.push(N::Bol);
                continue;
            }
            if c == b'$' {
                self.i += 1;
                v.push(N::Eol);
                continue;
            }
            let atom = match c {
                b'\\' => {
                    let ch = self.esc()?;
                    let mut t = vec![false; 128];
                    t[ch as usize] = true;
                    N::Set(t)
                }
                b'.' => N::Set(vec![true; 128]),
                b'(' => {
                    let col = self.i + 1;
                    self.i += 1;
                    let inner = self.alt(depth + 1)?;
                    if self.i < self.s.len() && self.s[self.i] == b')' {
                        self.i += 1;
                    } else {
                        return Err((col, "unmatched ("));
                    }
                    inner
                }
                b'[' => self.class()?,
                _ => {
                    self.i += 1;
                    let mut t = vec![false; 128];
                    t[c as usize] = true;
                    N::Set(t)
                }
            };
            let mut atom = atom;
            if self.i < self.s.len() {
                match self.s[self.i] {
                    b'*' => {
                        self.i += 1;
                        atom = N::Star(Box::new(atom));
                    }
                    b'+' => {
                        self.i += 1;
                        atom = N::Plus(Box::new(atom));
                    }
                    b'?' => {
                        self.i += 1;
                        atom = N::Quest(Box::new(atom));
                    }
                    _ => {}
                }
            }
            v.push(atom);
        }
        if v.is_empty() {
            Ok(N::Empty)
        } else {
            Ok(N::Cat(v))
        }
    }
    fn cc(&mut self, open: usize) -> R<(u8, usize)> {
        // read class char, return (char, start col)
        let p = self.i;
        let c = self.s[p];
        if c == b'-' {
            return Err((p + 1, "bad class"));
        }
        if c == b'\\' {
            let ch = self.esc()?;
            return Ok((ch, p + 1));
        }
        let _ = open;
        self.i += 1;
        Ok((c, p + 1))
    }
    fn class(&mut self) -> R<N> {
        let open = self.i + 1;
        self.i += 1;
        let mut neg = false;
        if self.i < self.s.len() && self.s[self.i] == b'^' {
            neg = true;
            self.i += 1;
        }
        let mut items: Vec<(u8, u8)> = Vec::new();
        loop {
            if self.i >= self.s.len() {
                return Err((open, "unterminated class"));
            }
            if self.s[self.i] == b']' {
                if items.is_empty() {
                    return Err((open, "empty class"));
                }
                self.i += 1;
                break;
            }
            let (x, xc) = self.cc(open)?;
            if self.i < self.s.len() && self.s[self.i] == b'-' {
                let dash = self.i + 1;
                self.i += 1;
                if self.i >= self.s.len() {
                    return Err((open, "unterminated class"));
                }
                if self.s[self.i] == b']' {
                    return Err((dash, "bad class"));
                }
                let (y, _) = self.cc(open)?;
                if y < x {
                    return Err((xc, "bad range"));
                }
                items.push((x, y));
            } else {
                items.push((x, x));
            }
        }
        let mut t = vec![false; 128];
        for ch in 0..128usize {
            let m = items.iter().any(|&(a, b)| (a as usize) <= ch && ch <= (b as usize));
            t[ch] = m != neg;
        }
        Ok(N::Set(t))
    }
}

fn ev(n: &N, s: &[u8], set: &Vec<bool>) -> Vec<bool> {
    let len = s.len();
    match n {
        N::Empty => set.clone(),
        N::Set(t) => {
            let mut o = vec![false; len + 1];
            for i in 0..len {
                if set[i] && t[(s[i] & 127) as usize] {
                    o[i + 1] = true;
                }
            }
            o
        }
        N::Bol => {
            let mut o = vec![false; len + 1];
            o[0] = set[0];
            o
        }
        N::Eol => {
            let mut o = vec![false; len + 1];
            o[len] = set[len];
            o
        }
        N::Cat(v) => {
            let mut cur = set.clone();
            for x in v {
                cur = ev(x, s, &cur);
            }
            cur
        }
        N::Alt(v) => {
            let mut o = vec![false; len + 1];
            for x in v {
                let r = ev(x, s, set);
                for i in 0..=len {
                    o[i] |= r[i];
                }
            }
            o
        }
        N::Quest(x) => {
            let mut o = ev(x, s, set);
            for i in 0..=len {
                o[i] |= set[i];
            }
            o
        }
        N::Star(x) => star(x, s, set),
        N::Plus(x) => {
            let first = ev(x, s, set);
            star(x, s, &first)
        }
    }
}

fn star(x: &N, s: &[u8], set: &Vec<bool>) -> Vec<bool> {
    let len = s.len();
    let mut res = set.clone();
    let mut cur = set.clone();
    loop {
        let nx = ev(x, s, &cur);
        let mut nc = vec![false; len + 1];
        let mut ch = false;
        for i in 0..=len {
            if nx[i] && !res[i] {
                res[i] = true;
                nc[i] = true;
                ch = true;
            }
        }
        if !ch {
            break;
        }
        cur = nc;
    }
    res
}

fn main() {
    let mut inp = String::new();
    stdin().read_to_string(&mut inp).unwrap();
    let mut out = String::new();
    let mut err = false;
    let mut cur: Option<N> = None;
    for line in inp.split('\n') {
        // trailing empty piece after final newline
        let _ = line;
    }
    let mut lines: Vec<&str> = inp.split('\n').collect();
    if inp.ends_with('\n') || inp.is_empty() {
        lines.pop();
    }
    for line in lines {
        if line.starts_with('/') && line.len() >= 2 {
            out.push_str(line);
            out.push('\n');
            let pat = &line.as_bytes()[1..line.len() - 1];
            let mut p = P { s: pat, i: 0 };
            match p.alt(0) {
                Ok(n) => cur = Some(n),
                Err((c, m)) => {
                    err = true;
                    cur = None;
                    out.push_str(&format!("error: column {}: {}\n", c, m));
                }
            }
        } else if let Some(n) = &cur {
            let s = line.as_bytes();
            let len = s.len();
            let mut found = None;
            for st in 0..=len {
                let mut set = vec![false; len + 1];
                set[st] = true;
                let r = ev(n, s, &set);
                let mut best = None;
                for e in (st..=len).rev() {
                    if r[e] {
                        best = Some(e);
                        break;
                    }
                }
                if let Some(e) = best {
                    found = Some((st, e));
                    break;
                }
            }
            match found {
                Some((a, b)) => out.push_str(&format!("{} {} [{}]\n", a, b, &line[a..b])),
                None => out.push_str("no match\n"),
            }
        }
    }
    print!("{}", out);
    if err {
        std::process::exit(1);
    }
}
```