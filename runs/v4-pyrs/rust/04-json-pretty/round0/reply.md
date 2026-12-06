```rust
use std::collections::HashSet;
use std::io::{Read, Write};

enum V {
    Str(Vec<u8>),
    Num(String),
    Lit(&'static str),
    Arr(Vec<V>),
    Obj(Vec<(Vec<u8>, V)>),
}

type R<T> = Result<T, (usize, String)>;

struct P<'a> {
    b: &'a [u8],
    p: usize,
}

fn e<T>(p: usize, m: &str) -> R<T> {
    Err((p, m.to_string()))
}

impl<'a> P<'a> {
    fn peek(&self) -> Option<u8> {
        self.b.get(self.p).copied()
    }
    fn ws(&mut self) {
        while let Some(c) = self.peek() {
            if c == b' ' || c == b'\t' || c == b'\n' {
                self.p += 1;
            } else {
                break;
            }
        }
    }
    fn value(&mut self) -> R<V> {
        match self.peek() {
            None => e(self.p, "expected value"),
            Some(b'{') => self.object(),
            Some(b'[') => self.array(),
            Some(b'"') => Ok(V::Str(self.string()?)),
            Some(c) if c == b'-' || c.is_ascii_digit() => self.number(),
            Some(b't') => self.lit("true"),
            Some(b'f') => self.lit("false"),
            Some(b'n') => self.lit("null"),
            _ => e(self.p, "expected value"),
        }
    }
    fn lit(&mut self, w: &'static str) -> R<V> {
        for &c in w.as_bytes() {
            if self.peek() != Some(c) {
                return e(self.p, "invalid literal");
            }
            self.p += 1;
        }
        Ok(V::Lit(w))
    }
    fn number(&mut self) -> R<V> {
        let st = self.p;
        if self.peek() == Some(b'-') {
            self.p += 1;
        }
        match self.peek() {
            Some(b'0') => {
                self.p += 1;
            }
            Some(c) if c.is_ascii_digit() => {
                while let Some(c) = self.peek() {
                    if c.is_ascii_digit() {
                        self.p += 1;
                    } else {
                        break;
                    }
                }
            }
            _ => return e(self.p, "invalid number"),
        }
        if let Some(c) = self.peek() {
            if c == b'.' || c == b'e' || c == b'E' || c.is_ascii_digit() {
                return e(self.p, "invalid number");
            }
        }
        Ok(V::Num(String::from_utf8_lossy(&self.b[st..self.p]).into_owned()))
    }
    fn string(&mut self) -> R<Vec<u8>> {
        self.p += 1;
        let mut out = Vec::new();
        loop {
            match self.peek() {
                None => return e(self.p, ""),
                Some(b'"') => {
                    self.p += 1;
                    return Ok(out);
                }
                Some(b'\\') => {
                    self.p += 1;
                    let c = match self.peek() {
                        None => return e(self.p, ""),
                        Some(c) => c,
                    };
                    let d = match c {
                        b'"' => b'"',
                        b'\\' => b'\\',
                        b'/' => b'/',
                        b'b' => 8,
                        b'f' => 12,
                        b'n' => 10,
                        b'r' => 13,
                        b't' => 9,
                        _ => return e(self.p, "invalid escape"),
                    };
                    out.push(d);
                    self.p += 1;
                }
                Some(c) if c < 32 || c == 127 => {
                    return e(self.p, "control character in string");
                }
                Some(c) => {
                    out.push(c);
                    self.p += 1;
                }
            }
        }
    }
    fn object(&mut self) -> R<V> {
        self.p += 1;
        self.ws();
        let mut items = Vec::new();
        if self.peek() == Some(b'}') {
            self.p += 1;
            return Ok(V::Obj(items));
        }
        let mut seen: HashSet<Vec<u8>> = HashSet::new();
        loop {
            self.ws();
            if self.peek() != Some(b'"') {
                return e(self.p, "expected key");
            }
            let kp = self.p;
            let k = self.string()?;
            if seen.contains(&k) {
                let mut s = String::from("duplicate key ");
                let mut o = Vec::new();
                pstr(&k, &mut o);
                s.push_str(&String::from_utf8_lossy(&o));
                return Err((kp, s));
            }
            seen.insert(k.clone());
            self.ws();
            if self.peek() != Some(b':') {
                return e(self.p, "expected ':'");
            }
            self.p += 1;
            self.ws();
            let v = self.value()?;
            items.push((k, v));
            self.ws();
            match self.peek() {
                Some(b',') => {
                    self.p += 1;
                }
                Some(b'}') => {
                    self.p += 1;
                    return Ok(V::Obj(items));
                }
                _ => return e(self.p, "expected ',' or '}'"),
            }
        }
    }
    fn array(&mut self) -> R<V> {
        self.p += 1;
        self.ws();
        let mut items = Vec::new();
        if self.peek() == Some(b']') {
            self.p += 1;
            return Ok(V::Arr(items));
        }
        loop {
            self.ws();
            let v = self.value()?;
            items.push(v);
            self.ws();
            match self.peek() {
                Some(b',') => {
                    self.p += 1;
                }
                Some(b']') => {
                    self.p += 1;
                    return Ok(V::Arr(items));
                }
                _ => return e(self.p, "expected ',' or ']'"),
            }
        }
    }
}

fn pstr(s: &[u8], o: &mut Vec<u8>) {
    o.push(b'"');
    for &c in s {
        match c {
            b'"' => o.extend_from_slice(b"\\\""),
            b'\\' => o.extend_from_slice(b"\\\\"),
            8 => o.extend_from_slice(b"\\b"),
            12 => o.extend_from_slice(b"\\f"),
            10 => o.extend_from_slice(b"\\n"),
            13 => o.extend_from_slice(b"\\r"),
            9 => o.extend_from_slice(b"\\t"),
            _ => o.push(c),
        }
    }
    o.push(b'"');
}

fn scalar(v: &V) -> bool {
    !matches!(v, V::Arr(_) | V::Obj(_))
}

fn pr(v: &V, ind: usize, o: &mut Vec<u8>) {
    match v {
        V::Str(s) => pstr(s, o),
        V::Num(n) => o.extend_from_slice(n.as_bytes()),
        V::Lit(l) => o.extend_from_slice(l.as_bytes()),
        V::Arr(a) => {
            if a.is_empty() {
                o.extend_from_slice(b"[]");
            } else if a.iter().all(scalar) {
                o.push(b'[');
                for (i, x) in a.iter().enumerate() {
                    if i > 0 {
                        o.extend_from_slice(b", ");
                    }
                    pr(x, ind, o);
                }
                o.push(b']');
            } else {
                o.extend_from_slice(b"[\n");
                for (i, x) in a.iter().enumerate() {
                    for _ in 0..ind + 2 {
                        o.push(b' ');
                    }
                    pr(x, ind + 2, o);
                    if i + 1 < a.len() {
                        o.push(b',');
                    }
                    o.push(b'\n');
                }
                for _ in 0..ind {
                    o.push(b' ');
                }
                o.push(b']');
            }
        }
        V::Obj(m) => {
            if m.is_empty() {
                o.extend_from_slice(b"{}");
            } else {
                let mut idx: Vec<usize> = (0..m.len()).collect();
                idx.sort_by(|&a, &b| m[a].0.cmp(&m[b].0));
                o.extend_from_slice(b"{\n");
                for (n, &i) in idx.iter().enumerate() {
                    for _ in 0..ind + 2 {
                        o.push(b' ');
                    }
                    pstr(&m[i].0, o);
                    o.extend_from_slice(b": ");
                    pr(&m[i].1, ind + 2, o);
                    if n + 1 < m.len() {
                        o.push(b',');
                    }
                    o.push(b'\n');
                }
                for _ in 0..ind {
                    o.push(b' ');
                }
                o.push(b'}');
            }
        }
    }
}

fn doc(text: &[u8]) -> R<V> {
    let mut p = P { b: text, p: 0 };
    p.ws();
    let v = p.value()?;
    p.ws();
    if p.p < text.len() {
        return e(p.p, "trailing content");
    }
    Ok(v)
}

fn main() {
    let mut inp = Vec::new();
    std::io::stdin().read_to_end(&mut inp).unwrap();
    let mut lines: Vec<&[u8]> = inp.split(|&c| c == b'\n').collect();
    if let Some(l) = lines.last() {
        if l.is_empty() {
            lines.pop();
        }
    }
    // documents: (start line, text)
    let mut docs: Vec<(usize, Vec<u8>)> = Vec::new();
    let mut cur: Vec<u8> = Vec::new();
    let mut start = 1usize;
    for (i, l) in lines.iter().enumerate() {
        if *l == b"---" {
            docs.push((start, std::mem::take(&mut cur)));
            start = i + 2;
        } else {
            cur.extend_from_slice(l);
            cur.push(b'\n');
        }
    }
    docs.push((start, cur));
    let mut out: Vec<u8> = Vec::new();
    let mut bad = false;
    for (n, (s, t)) in docs.iter().enumerate() {
        if n > 0 {
            out.extend_from_slice(b"---\n");
        }
        match doc(t) {
            Ok(v) => {
                pr(&v, 0, &mut out);
                out.push(b'\n');
            }
            Err((pos, msg)) => {
                bad = true;
                let msg = if pos == t.len() {
                    "unexpected end of input".to_string()
                } else {
                    msg
                };
                let mut line = *s;
                let mut ls = 0usize;
                for i in 0..pos {
                    if t[i] == b'\n' {
                        line += 1;
                        ls = i + 1;
                    }
                }
                let col = pos - ls + 1;
                out.extend_from_slice(
                    format!("error at line {}, column {}: {}\n", line, col, msg).as_bytes(),
                );
            }
        }
    }
    let so = std::io::stdout();
    let mut h = so.lock();
    h.write_all(&out).unwrap();
    h.flush().unwrap();
    std::process::exit(if bad { 1 } else { 0 });
}
```