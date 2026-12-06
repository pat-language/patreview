```rust
use std::collections::HashMap;
use std::io::Write;

#[derive(Clone, Debug, PartialEq)]
enum Tok {
    Int(i64),
    Name(String),
    Kw(String),
    Op(String),
}

enum Expr {
    Num(i64),
    Var(String),
    Call(String, Vec<Expr>),
    Neg(Box<Expr>),
    Not(Box<Expr>),
    Bin(String, Box<Expr>, Box<Expr>),
    And(Box<Expr>, Box<Expr>),
    Or(Box<Expr>, Box<Expr>),
}

enum Kind {
    Let(String, Expr),
    Assign(String, Expr),
    CallS(Expr),
    Print(Vec<Expr>),
    If(Expr),
    Else,
    End,
    While(Expr),
    Func(String, Vec<String>),
    Return(Expr),
}

struct Stmt {
    line: usize,
    kind: Kind,
    jump: usize,
}

const KWS: [&str; 10] = [
    "let", "print", "if", "else", "end", "while", "func", "return", "and", "or",
];

fn tokenize(s: &str) -> Option<Vec<Tok>> {
    let b = s.as_bytes();
    let mut i = 0;
    let mut v = Vec::new();
    while i < b.len() {
        let c = b[i];
        if c == b' ' {
            i += 1;
        } else if c.is_ascii_alphanumeric() || c == b'_' {
            let st = i;
            while i < b.len() && (b[i].is_ascii_alphanumeric() || b[i] == b'_') {
                i += 1;
            }
            let w = &s[st..i];
            if w.bytes().all(|x| x.is_ascii_digit()) {
                v.push(Tok::Int(w.parse::<i64>().unwrap_or(0)));
            } else if w.as_bytes()[0].is_ascii_digit() {
                return None;
            } else if KWS.contains(&w) || w == "not" {
                v.push(Tok::Kw(w.to_string()));
            } else {
                v.push(Tok::Name(w.to_string()));
            }
        } else {
            let two = if i + 1 < b.len() { &s[i..i + 2] } else { "" };
            if ["==", "!=", "<=", ">="].contains(&two) {
                v.push(Tok::Op(two.to_string()));
                i += 2;
            } else if "<>=+-*/%(),".contains(c as char) {
                v.push(Tok::Op((c as char).to_string()));
                i += 1;
            } else {
                return None;
            }
        }
    }
    Some(v)
}

struct P {
    t: Vec<Tok>,
    p: usize,
}

impl P {
    fn peek(&self) -> Option<&Tok> {
        self.t.get(self.p)
    }
    fn is_op(&self, o: &str) -> bool {
        matches!(self.peek(), Some(Tok::Op(x)) if x == o)
    }
    fn is_kw(&self, o: &str) -> bool {
        matches!(self.peek(), Some(Tok::Kw(x)) if x == o)
    }
    fn expect_op(&mut self, o: &str) -> Option<()> {
        if self.is_op(o) {
            self.p += 1;
            Some(())
        } else {
            None
        }
    }
    fn name(&mut self) -> Option<String> {
        if let Some(Tok::Name(n)) = self.peek() {
            let n = n.clone();
            self.p += 1;
            Some(n)
        } else {
            None
        }
    }
    fn expr(&mut self) -> Option<Expr> {
        let mut l = self.and()?;
        while self.is_kw("or") {
            self.p += 1;
            let r = self.and()?;
            l = Expr::Or(Box::new(l), Box::new(r));
        }
        Some(l)
    }
    fn and(&mut self) -> Option<Expr> {
        let mut l = self.not()?;
        while self.is_kw("and") {
            self.p += 1;
            let r = self.not()?;
            l = Expr::And(Box::new(l), Box::new(r));
        }
        Some(l)
    }
    fn not(&mut self) -> Option<Expr> {
        if self.is_kw("not") {
            self.p += 1;
            let e = self.not()?;
            return Some(Expr::Not(Box::new(e)));
        }
        let l = self.sum()?;
        if let Some(Tok::Op(o)) = self.peek() {
            if ["==", "!=", "<", "<=", ">", ">="].contains(&o.as_str()) {
                let o = o.clone();
                self.p += 1;
                let r = self.sum()?;
                return Some(Expr::Bin(o, Box::new(l), Box::new(r)));
            }
        }
        Some(l)
    }
    fn sum(&mut self) -> Option<Expr> {
        let mut l = self.product()?;
        loop {
            if let Some(Tok::Op(o)) = self.peek() {
                if o == "+" || o == "-" {
                    let o = o.clone();
                    self.p += 1;
                    let r = self.product()?;
                    l = Expr::Bin(o, Box::new(l), Box::new(r));
                    continue;
                }
            }
            return Some(l);
        }
    }
    fn product(&mut self) -> Option<Expr> {
        let mut l = self.unary()?;
        loop {
            if let Some(Tok::Op(o)) = self.peek() {
                if o == "*" || o == "/" || o == "%" {
                    let o = o.clone();
                    self.p += 1;
                    let r = self.unary()?;
                    l = Expr::Bin(o, Box::new(l), Box::new(r));
                    continue;
                }
            }
            return Some(l);
        }
    }
    fn unary(&mut self) -> Option<Expr> {
        match self.peek()?.clone() {
            Tok::Op(o) if o == "-" => {
                self.p += 1;
                let e = self.unary()?;
                Some(Expr::Neg(Box::new(e)))
            }
            Tok::Op(o) if o == "(" => {
                self.p += 1;
                let e = self.expr()?;
                self.expect_op(")")?;
                Some(e)
            }
            Tok::Int(n) => {
                self.p += 1;
                Some(Expr::Num(n))
            }
            Tok::Name(n) => {
                self.p += 1;
                if self.is_op("(") {
                    self.p += 1;
                    let mut args = Vec::new();
                    if !self.is_op(")") {
                        args.push(self.expr()?);
                        while self.is_op(",") {
                            self.p += 1;
                            args.push(self.expr()?);
                        }
                    }
                    self.expect_op(")")?;
                    Some(Expr::Call(n, args))
                } else {
                    Some(Expr::Var(n))
                }
            }
            _ => None,
        }
    }
    fn done(&self) -> Option<()> {
        if self.p == self.t.len() {
            Some(())
        } else {
            None
        }
    }
    fn stmt(&mut self) -> Option<Kind> {
        let t = self.peek()?.clone();
        let k = match t {
            Tok::Kw(k) => {
                self.p += 1;
                match k.as_str() {
                    "let" => {
                        let n = self.name()?;
                        self.expect_op("=")?;
                        Kind::Let(n, self.expr()?)
                    }
                    "print" => {
                        let mut v = vec![self.expr()?];
                        while self.is_op(",") {
                            self.p += 1;
                            v.push(self.expr()?);
                        }
                        Kind::Print(v)
                    }
                    "if" => Kind::If(self.expr()?),
                    "while" => Kind::While(self.expr()?),
                    "else" => Kind::Else,
                    "end" => Kind::End,
                    "return" => Kind::Return(self.expr()?),
                    "func" => {
                        let n = self.name()?;
                        self.expect_op("(")?;
                        let mut ps = Vec::new();
                        if !self.is_op(")") {
                            ps.push(self.name()?);
                            while self.is_op(",") {
                                self.p += 1;
                                ps.push(self.name()?);
                            }
                        }
                        self.expect_op(")")?;
                        Kind::Func(n, ps)
                    }
                    _ => return None,
                }
            }
            Tok::Name(n) => {
                if matches!(self.t.get(self.p + 1), Some(Tok::Op(o)) if o == "=") {
                    self.p += 2;
                    Kind::Assign(n, self.expr()?)
                } else if matches!(self.t.get(self.p + 1), Some(Tok::Op(o)) if o == "(") {
                    Kind::CallS(self.unary()?)
                } else {
                    return None;
                }
            }
            _ => return None,
        };
        self.done()?;
        Some(k)
    }
}

type E = (usize, String);

struct Interp<'a> {
    stmts: &'a [Stmt],
    funcs: &'a HashMap<String, (Vec<String>, usize)>,
    out: String,
    depth: usize,
}

impl<'a> Interp<'a> {
    fn eval(&mut self, e: &'a Expr, sc: &mut HashMap<String, i64>, line: usize) -> Result<i64, E> {
        Ok(match e {
            Expr::Num(n) => *n,
            Expr::Var(n) => match sc.get(n) {
                Some(v) => *v,
                None => return Err((line, format!("undefined variable {}", n))),
            },
            Expr::Neg(a) => self.eval(a, sc, line)?.wrapping_neg(),
            Expr::Not(a) => (self.eval(a, sc, line)? == 0) as i64,
            Expr::And(a, b) => {
                if self.eval(a, sc, line)? == 0 {
                    0
                } else {
                    (self.eval(b, sc, line)? != 0) as i64
                }
            }
            Expr::Or(a, b) => {
                if self.eval(a, sc, line)? != 0 {
                    1
                } else {
                    (self.eval(b, sc, line)? != 0) as i64
                }
            }
            Expr::Bin(o, a, b) => {
                let x = self.eval(a, sc, line)?;
                let y = self.eval(b, sc, line)?;
                match o.as_str() {
                    "+" => x.wrapping_add(y),
                    "-" => x.wrapping_sub(y),
                    "*" => x.wrapping_mul(y),
                    "/" | "%" => {
                        if y == 0 {
                            return Err((line, "division by zero".to_string()));
                        }
                        if o == "/" {
                            x.wrapping_div(y)
                        } else {
                            x.wrapping_rem(y)
                        }
                    }
                    "==" => (x == y) as i64,
                    "!=" => (x != y) as i64,
                    "<" => (x < y) as i64,
                    "<=" => (x <= y) as i64,
                    ">" => (x > y) as i64,
                    _ => (x >= y) as i64,
                }
            }
            Expr::Call(n, args) => {
                let funcs = self.funcs;
                let (params, idx) = match funcs.get(n) {
                    Some(f) => f,
                    None => return Err((line, format!("undefined function {}", n))),
                };
                if params.len() != args.len() {
                    return Err((line, format!("wrong number of arguments for {}", n)));
                }
                let mut ns = HashMap::new();
                for (p, a) in params.iter().zip(args.iter()) {
                    let v = self.eval(a, sc, line)?;
                    ns.insert(p.clone(), v);
                }
                if self.depth >= 50 {
                    return Err((line, "stack overflow".to_string()));
                }
                self.depth += 1;
                let end = self.stmts[*idx].jump;
                let r = self.exec(*idx + 1, end, &mut ns);
                self.depth -= 1;
                r?.unwrap_or(0)
            }
        })
    }

    fn exec(&mut self, start: usize, end: usize, sc: &mut HashMap<String, i64>) -> Result<Option<i64>, E> {
        let stmts = self.stmts;
        let mut pc = start;
        while pc < end {
            let s = &stmts[pc];
            let line = s.line;
            match &s.kind {
                Kind::Let(n, e) => {
                    let v = self.eval(e, sc, line)?;
                    sc.insert(n.clone(), v);
                    pc += 1;
                }
                Kind::Assign(n, e) => {
                    let v = self.eval(e, sc, line)?;
                    if !sc.contains_key(n) {
                        return Err((line, format!("undefined variable {}", n)));
                    }
                    sc.insert(n.clone(), v);
                    pc += 1;
                }
                Kind::CallS(e) => {
                    self.eval(e, sc, line)?;
                    pc += 1;
                }
                Kind::Print(es) => {
                    let mut vs = Vec::new();
                    for e in es {
                        vs.push(self.eval(e, sc, line)?.to_string());
                    }
                    self.out.push_str(&vs.join(" "));
                    self.out.push('\n');
                    pc += 1;
                }
                Kind::If(e) => {
                    if self.eval(e, sc, line)? != 0 {
                        pc += 1;
                    } else {
                        pc = s.jump + 1;
                    }
                }
                Kind::While(e) => {
                    if self.eval(e, sc, line)? != 0 {
                        pc += 1;
                    } else {
                        pc = s.jump + 1;
                    }
                }
                Kind::Else => pc = s.jump + 1,
                Kind::End => {
                    if s.jump != usize::MAX {
                        pc = s.jump;
                    } else {
                        pc += 1;
                    }
                }
                Kind::Func(..) => pc = s.jump + 1,
                Kind::Return(e) => {
                    let v = self.eval(e, sc, line)?;
                    return Ok(Some(v));
                }
            }
        }
        Ok(None)
    }
}

fn main() {
    let mut inp = String::new();
    std::io::Read::read_to_string(&mut std::io::stdin(), &mut inp).unwrap();
    let mut stmts: Vec<Stmt> = Vec::new();
    let mut funcs: HashMap<String, (Vec<String>, usize)> = HashMap::new();
    // (kind 0 if,1 while,2 func ; line; idx; else_idx)
    let mut stack: Vec<(u8, usize, usize, Option<usize>)> = Vec::new();
    let fail = |n: usize, m: String| -> ! {
        println!("line {}: {}", n, m);
        std::process::exit(2);
    };
    for (i, raw) in inp.split('\n').enumerate() {
        let ln = i + 1;
        let l = match raw.find('#') {
            Some(p) => &raw[..p],
            None => raw,
        };
        if l.bytes().all(|c| c == b' ') {
            continue;
        }
        let toks = match tokenize(l) {
            Some(t) => t,
            None => fail(ln, "syntax error".into()),
        };
        let mut p = P { t: toks, p: 0 };
        let kind = match p.stmt() {
            Some(k) => k,
            None => fail(ln, "syntax error".into()),
        };
        let idx = stmts.len();
        match &kind {
            Kind::Func(n, ps) => {
                if !stack.is_empty() {
                    fail(ln, "nested func".into());
                }
                if funcs.contains_key(n) {
                    fail(ln, format!("duplicate func {}", n));
                }
                for (j, q) in ps.iter().enumerate() {
                    if ps[..j].contains(q) {
                        fail(ln, format!("duplicate parameter {}", q));
                    }
                }
                funcs.insert(n.clone(), (ps.clone(), idx));
                stack.push((2, ln, idx, None));
            }
            Kind::Return(_) => {
                if !stack.iter().any(|b| b.0 == 2) {
                    fail(ln, "return outside func".into());
                }
            }
            Kind::If(_) => stack.push((0, ln, idx, None)),
            Kind::While(_) => stack.push((1, ln, idx, None)),
            Kind::Else => {
                match stack.last_mut() {
                    Some(b) if b.0 == 0 && b.3.is_none() => {
                        b.3 = Some(idx);
                        let ifi = b.2;
                        stmts[ifi].jump = idx;
                    }
                    _ => fail(ln, "unexpected else".into()),
                }
            }
            Kind::End => {
                let b = match stack.pop() {
                    Some(b) => b,
                    None => fail(ln, "unexpected end".into()),
                };
                match b.0 {
                    0 => {
                        if let Some(e) = b.3 {
                            stmts[e].jump = idx;
                        } else {
                            stmts[b.2].jump = idx;
                        }
                    }
                    1 => {
                        stmts[b.2].jump = idx;
                    }
                    _ => {
                        stmts[b.2].jump = idx;
                    }
                }
            }
            _ => {}
        }
        let jump = if let Kind::End = kind {
            // set to while start if applicable
            usize::MAX
        } else {
            0
        };
        let is_end = matches!(kind, Kind::End);
        stmts.push(Stmt { line: ln, kind, jump });
        if is_end {
            // find the opener: stmts[x].jump == idx with While kind
            for x in (0..idx).rev() {
                if stmts[x].jump == idx && matches!(stmts[x].kind, Kind::While(_)) {
                    stmts[idx].jump = x;
                    break;
                }
            }
        }
    }
    if let Some(b) = stack.last() {
        fail(b.1, "missing end".into());
    }
    let mut it = Interp { stmts: &stmts, funcs: &funcs, out: String::new(), depth: 0 };
    let mut sc = HashMap::new();
    let r = it.exec(0, stmts.len(), &mut sc);
    let mut code = 0;
    if let Err((l, m)) = r {
        it.out.push_str(&format!("line {}: {}\n", l, m));
        code = 1;
    }
    let so = std::io::stdout();
    let mut h = so.lock();
    h.write_all(it.out.as_bytes()).unwrap();
    h.flush().unwrap();
    std::process::exit(code);
}
```