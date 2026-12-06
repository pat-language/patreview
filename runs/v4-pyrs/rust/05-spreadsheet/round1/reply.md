The compile error came from `use std::io::*`, which shadowed `Result` with `io::Result`. I changed the alias to `std::result::Result`. I also removed the `unsafe` pointer cast in `cell_val` by copying the `&'a Vec` reference out of `self` before matching.

```rust
use std::io::*;

#[derive(Clone, Copy, PartialEq)]
enum E { Parse, Ref, Cycle, Div0 }
type V = std::result::Result<i64, E>;

enum Expr {
    Num(i64),
    Ref(usize),
    Neg(Box<Expr>),
    Bin(u8, Box<Expr>, Box<Expr>),
    Call(u8, Vec<Arg>),
}
enum Arg {
    Item(Expr),
    Range(usize, usize, usize, usize), // c1,r1,c2,r2 normalized
}
enum Cell { Parse, Ref, Ast(Expr) }

#[derive(Clone, PartialEq)]
enum Tok { Num(i64), Word(String), Sym(u8) }

fn valid_cell(s: &str) -> Option<usize> {
    let b = s.as_bytes();
    if b.len() < 2 || !b[0].is_ascii_uppercase() { return None; }
    let d = &b[1..];
    if !d.iter().all(|c| c.is_ascii_digit()) || d[0] == b'0' || d.len() > 2 { return None; }
    let r: usize = std::str::from_utf8(d).unwrap().parse().ok()?;
    if r < 1 || r > 99 { return None; }
    Some((r - 1) * 26 + (b[0] - b'A') as usize)
}

fn ref_pattern(s: &str) -> bool {
    let b = s.as_bytes();
    let mut i = 0;
    while i < b.len() && b[i].is_ascii_uppercase() { i += 1; }
    i >= 1 && i < b.len() && b[i..].iter().all(|c| c.is_ascii_digit())
}

fn tokenize(s: &str) -> Option<Vec<Tok>> {
    let b = s.as_bytes();
    let mut i = 0;
    let mut v = Vec::new();
    while i < b.len() {
        let c = b[i];
        if c == b' ' { i += 1; }
        else if c.is_ascii_digit() {
            let mut n: i64 = 0;
            while i < b.len() && b[i].is_ascii_digit() {
                n = n.wrapping_mul(10).wrapping_add((b[i] - b'0') as i64);
                i += 1;
            }
            v.push(Tok::Num(n));
        } else if c.is_ascii_alphabetic() {
            let st = i;
            while i < b.len() && b[i].is_ascii_alphanumeric() { i += 1; }
            v.push(Tok::Word(s[st..i].to_string()));
        } else if b"+-*/(),:".contains(&c) {
            v.push(Tok::Sym(c));
            i += 1;
        } else { return None; }
    }
    Some(v)
}

struct P { t: Vec<Tok>, p: usize, invalid: bool }

impl P {
    fn peek(&self) -> Option<&Tok> { self.t.get(self.p) }
    fn sym(&self, c: u8) -> bool { self.peek() == Some(&Tok::Sym(c)) }
    fn expr(&mut self) -> Option<Expr> {
        let mut l = self.term()?;
        loop {
            let op = if self.sym(b'+') { b'+' } else if self.sym(b'-') { b'-' } else { break };
            self.p += 1;
            let r = self.term()?;
            l = Expr::Bin(op, Box::new(l), Box::new(r));
        }
        Some(l)
    }
    fn term(&mut self) -> Option<Expr> {
        let mut l = self.unary()?;
        loop {
            let op = if self.sym(b'*') { b'*' } else if self.sym(b'/') { b'/' } else { break };
            self.p += 1;
            let r = self.unary()?;
            l = Expr::Bin(op, Box::new(l), Box::new(r));
        }
        Some(l)
    }
    fn unary(&mut self) -> Option<Expr> {
        if self.sym(b'-') {
            self.p += 1;
            let e = self.unary()?;
            return Some(Expr::Neg(Box::new(e)));
        }
        self.primary()
    }
    fn refw(&mut self) -> Option<Option<usize>> {
        if let Some(Tok::Word(w)) = self.peek().cloned() {
            if !ref_pattern(&w) { return None; }
            self.p += 1;
            let c = valid_cell(&w);
            if c.is_none() { self.invalid = true; }
            return Some(c);
        }
        None
    }
    fn primary(&mut self) -> Option<Expr> {
        let t = self.peek()?.clone();
        match t {
            Tok::Num(n) => { self.p += 1; Some(Expr::Num(n)) }
            Tok::Sym(b'(') => {
                self.p += 1;
                let e = self.expr()?;
                if !self.sym(b')') { return None; }
                self.p += 1;
                Some(e)
            }
            Tok::Word(w) => {
                if self.t.get(self.p + 1) == Some(&Tok::Sym(b'(')) {
                    let f = match w.as_str() {
                        "SUM" => 0, "MIN" => 1, "MAX" => 2, "COUNT" => 3, _ => return None,
                    };
                    self.p += 2;
                    let mut args = Vec::new();
                    loop {
                        args.push(self.arg()?);
                        if self.sym(b',') { self.p += 1; continue; }
                        break;
                    }
                    if !self.sym(b')') { return None; }
                    self.p += 1;
                    Some(Expr::Call(f, args))
                } else {
                    let r = self.refw()?;
                    Some(Expr::Ref(r.unwrap_or(0)))
                }
            }
            _ => None,
        }
    }
    fn arg(&mut self) -> Option<Arg> {
        if let Some(Tok::Word(_)) = self.peek() {
            if self.t.get(self.p + 1) == Some(&Tok::Sym(b':')) {
                let a = self.refw()?;
                self.p += 1;
                let b = self.refw()?;
                let (a, b) = (a.unwrap_or(0), b.unwrap_or(0));
                let (c1, r1, c2, r2) = (a % 26, a / 26, b % 26, b / 26);
                return Some(Arg::Range(c1.min(c2), r1.min(r2), c1.max(c2), r1.max(r2)));
            }
        }
        Some(Arg::Item(self.expr()?))
    }
}

fn parse_formula(s: &str) -> Cell {
    let t = match tokenize(s) { Some(t) => t, None => return Cell::Parse };
    let mut p = P { t, p: 0, invalid: false };
    match p.expr() {
        Some(e) if p.p == p.t.len() => if p.invalid { Cell::Ref } else { Cell::Ast(e) },
        _ => Cell::Parse,
    }
}

fn collect(e: &Expr, out: &mut Vec<usize>) {
    match e {
        Expr::Num(_) => {}
        Expr::Ref(i) => out.push(*i),
        Expr::Neg(a) => collect(a, out),
        Expr::Bin(_, a, b) => { collect(a, out); collect(b, out); }
        Expr::Call(_, args) => for a in args {
            match a {
                Arg::Item(e) => collect(e, out),
                Arg::Range(c1, r1, c2, r2) => {
                    for r in *r1..=*r2 { for c in *c1..=*c2 { out.push(r * 26 + c); } }
                }
            }
        },
    }
}

const N: usize = 26 * 99;

struct S<'a> {
    cells: &'a Vec<Option<Cell>>,
    adj: Vec<Vec<usize>>,
    idx: Vec<i32>, low: Vec<i32>, on: Vec<bool>, stack: Vec<usize>, cnt: i32,
    cyc: Vec<bool>,
    memo: Vec<Option<V>>,
}

impl<'a> S<'a> {
    fn tarjan(&mut self, v: usize) {
        self.idx[v] = self.cnt; self.low[v] = self.cnt; self.cnt += 1;
        self.stack.push(v); self.on[v] = true;
        for k in 0..self.adj[v].len() {
            let w = self.adj[v][k];
            if self.idx[w] < 0 {
                self.tarjan(w);
                self.low[v] = self.low[v].min(self.low[w]);
            } else if self.on[w] {
                self.low[v] = self.low[v].min(self.idx[w]);
            }
        }
        if self.low[v] == self.idx[v] {
            let mut comp = Vec::new();
            loop {
                let w = self.stack.pop().unwrap();
                self.on[w] = false;
                comp.push(w);
                if w == v { break; }
            }
            let mut c = comp.len() > 1;
            for &m in &comp {
                for &w in &self.adj[m] {
                    if w == m || self.cyc[w] { c = true; }
                }
            }
            for &m in &comp { self.cyc[m] = c; }
        }
    }
    fn cell_val(&mut self, i: usize) -> V {
        if let Some(v) = self.memo[i] { return v; }
        let cells: &'a Vec<Option<Cell>> = self.cells;
        let r = match &cells[i] {
            None => Ok(0),
            Some(Cell::Parse) => Err(E::Parse),
            Some(Cell::Ref) => Err(E::Ref),
            Some(Cell::Ast(e)) => {
                if self.cyc[i] { Err(E::Cycle) } else { self.eval(e) }
            }
        };
        self.memo[i] = Some(r);
        r
    }
    fn eval(&mut self, e: &Expr) -> V {
        match e {
            Expr::Num(n) => Ok(*n),
            Expr::Ref(i) => self.cell_val(*i),
            Expr::Neg(a) => self.eval(a).map(|x| x.wrapping_neg()),
            Expr::Bin(op, a, b) => {
                let x = self.eval(a)?;
                let y = self.eval(b)?;
                match *op {
                    b'+' => Ok(x.wrapping_add(y)),
                    b'-' => Ok(x.wrapping_sub(y)),
                    b'*' => Ok(x.wrapping_mul(y)),
                    _ => if y == 0 { Err(E::Div0) } else { Ok(x.wrapping_div(y)) },
                }
            }
            Expr::Call(f, args) => {
                let mut items: Vec<i64> = Vec::new();
                for a in args {
                    match a {
                        Arg::Item(e) => items.push(self.eval(e)?),
                        Arg::Range(c1, r1, c2, r2) => {
                            for r in *r1..=*r2 {
                                for c in *c1..=*c2 {
                                    let i = r * 26 + c;
                                    if self.cells[i].is_some() {
                                        items.push(self.cell_val(i)?);
                                    }
                                }
                            }
                        }
                    }
                }
                Ok(match *f {
                    0 => items.iter().fold(0i64, |a, b| a.wrapping_add(*b)),
                    1 => items.iter().copied().min().unwrap_or(0),
                    2 => items.iter().copied().max().unwrap_or(0),
                    _ => items.len() as i64,
                })
            }
        }
    }
}

fn compute(cells: &Vec<Option<Cell>>) -> Vec<V> {
    let mut adj: Vec<Vec<usize>> = vec![Vec::new(); N];
    for i in 0..N {
        if let Some(Cell::Ast(e)) = &cells[i] { collect(e, &mut adj[i]); }
    }
    let mut s = S {
        cells, adj,
        idx: vec![-1; N], low: vec![0; N], on: vec![false; N], stack: vec![], cnt: 0,
        cyc: vec![false; N], memo: vec![None; N],
    };
    for i in 0..N {
        if s.idx[i] < 0 { s.tarjan(i); }
    }
    (0..N).map(|i| s.cell_val(i)).collect()
}

fn name(i: usize) -> String {
    format!("{}{}", (b'A' + (i % 26) as u8) as char, i / 26 + 1)
}
fn show(v: V) -> String {
    match v {
        Ok(n) => n.to_string(),
        Err(E::Parse) => "#PARSE".into(),
        Err(E::Ref) => "#REF".into(),
        Err(E::Cycle) => "#CYCLE".into(),
        Err(E::Div0) => "#DIV0".into(),
    }
}

fn run() {
    let mut inp = String::new();
    stdin().read_to_string(&mut inp).unwrap();
    let mut lines: Vec<&str> = inp.split('\n').collect();
    if let Some(l) = lines.last() { if l.is_empty() { lines.pop(); } }
    let mut cells: Vec<Option<Cell>> = (0..N).map(|_| None).collect();
    let mut out = String::new();
    let mut bad = false;
    let mut cache: Option<Vec<V>> = None;
    for (ln, line) in lines.iter().enumerate() {
        if line.chars().all(|c| c == ' ') { continue; }
        let b = line.as_bytes();
        // try set line
        let mut i = 0;
        while i < b.len() && b[i] == b' ' { i += 1; }
        let st = i;
        if i < b.len() && b[i].is_ascii_uppercase() {
            i += 1;
            while i < b.len() && b[i].is_ascii_digit() { i += 1; }
            let nm = &line[st..i];
            if let Some(ci) = valid_cell(nm) {
                while i < b.len() && b[i] == b' ' { i += 1; }
                if i < b.len() && b[i] == b'=' {
                    cells[ci] = Some(parse_formula(&line[i + 1..]));
                    cache = None;
                    continue;
                }
            }
        }
        let toks: Vec<&str> = line.split(' ').filter(|t| !t.is_empty()).collect();
        if toks.len() == 2 && (toks[0] == "clear" || toks[0] == "print") {
            if let Some(ci) = valid_cell(toks[1]) {
                if toks[0] == "clear" {
                    cells[ci] = None;
                    cache = None;
                } else {
                    if cells[ci].is_none() {
                        out.push_str(&format!("{} empty\n", toks[1]));
                    } else {
                        if cache.is_none() { cache = Some(compute(&cells)); }
                        out.push_str(&format!("{} {}\n", toks[1], show(cache.as_ref().unwrap()[ci])));
                    }
                }
                continue;
            }
        }
        bad = true;
        out.push_str(&format!("line {}: bad command\n", ln + 1));
    }
    out.push_str("---\n");
    let vals = compute(&cells);
    for i in 0..N {
        if cells[i].is_some() {
            out.push_str(&format!("{} {}\n", name(i), show(vals[i])));
        }
    }
    stdout().write_all(out.as_bytes()).unwrap();
    stdout().flush().unwrap();
    std::process::exit(if bad { 1 } else { 0 });
}

fn main() {
    let h = std::thread::Builder::new().stack_size(256 << 20).spawn(run).unwrap();
    h.join().unwrap();
}
```