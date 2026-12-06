```rust
use std::collections::HashMap;
use std::io::{Read, Write};

#[derive(Clone, PartialEq)]
enum K {
    Int,
    Name,
    Op(char),
    Bad,
}
struct Tok {
    k: K,
    s: String,
    col: usize,
}
enum Node {
    Num(i64),
    Var(String),
    Neg(Box<Node>),
    Bin(char, Box<Node>, Box<Node>),
}
struct P {
    t: Vec<Tok>,
    i: usize,
    len: usize,
}
type R = Result<Node, String>;

impl P {
    fn err(&self) -> String {
        match self.t.get(self.i) {
            None => format!(
                "error at column {}: unexpected end of input",
                self.len + 1
            ),
            Some(t) => {
                if t.k == K::Bad {
                    format!("error at column {}: unexpected character '{}'", t.col, t.s)
                } else {
                    format!("error at column {}: unexpected token '{}'", t.col, t.s)
                }
            }
        }
    }
    fn op(&self) -> Option<char> {
        match self.t.get(self.i) {
            Some(Tok { k: K::Op(c), .. }) => Some(*c),
            _ => None,
        }
    }
    fn expr(&mut self) -> R {
        let mut l = self.term()?;
        while let Some(c) = self.op() {
            if c == '+' || c == '-' {
                self.i += 1;
                let r = self.term()?;
                l = Node::Bin(c, Box::new(l), Box::new(r));
            } else {
                break;
            }
        }
        Ok(l)
    }
    fn term(&mut self) -> R {
        let mut l = self.factor()?;
        while let Some(c) = self.op() {
            if c == '*' || c == '/' || c == '%' {
                self.i += 1;
                let r = self.factor()?;
                l = Node::Bin(c, Box::new(l), Box::new(r));
            } else {
                break;
            }
        }
        Ok(l)
    }
    fn factor(&mut self) -> R {
        if self.op() == Some('-') {
            self.i += 1;
            let f = self.factor()?;
            return Ok(Node::Neg(Box::new(f)));
        }
        let a = self.atom()?;
        if self.op() == Some('^') {
            self.i += 1;
            let f = self.factor()?;
            return Ok(Node::Bin('^', Box::new(a), Box::new(f)));
        }
        Ok(a)
    }
    fn atom(&mut self) -> R {
        match self.t.get(self.i) {
            Some(t) => match t.k {
                K::Int => {
                    let v: i64 = t.s.parse().unwrap_or(0);
                    self.i += 1;
                    Ok(Node::Num(v))
                }
                K::Name => {
                    let s = t.s.clone();
                    self.i += 1;
                    Ok(Node::Var(s))
                }
                K::Op('(') => {
                    self.i += 1;
                    let e = self.expr()?;
                    if self.op() == Some(')') {
                        self.i += 1;
                        Ok(e)
                    } else {
                        Err(self.err())
                    }
                }
                _ => Err(self.err()),
            },
            None => Err(self.err()),
        }
    }
}

fn form(n: &Node, o: &mut String) {
    match n {
        Node::Num(v) => o.push_str(&v.to_string()),
        Node::Var(s) => o.push_str(s),
        Node::Neg(x) => {
            o.push_str("(-");
            form(x, o);
            o.push(')');
        }
        Node::Bin(c, l, r) => {
            o.push('(');
            form(l, o);
            o.push(' ');
            o.push(*c);
            o.push(' ');
            form(r, o);
            o.push(')');
        }
    }
}

fn eval(n: &Node, env: &HashMap<String, i64>) -> Result<i64, String> {
    match n {
        Node::Num(v) => Ok(*v),
        Node::Var(s) => env
            .get(s)
            .copied()
            .ok_or_else(|| format!("undefined variable {}", s)),
        Node::Neg(x) => Ok(eval(x, env)?.wrapping_neg()),
        Node::Bin(c, l, r) => {
            let a = eval(l, env)?;
            let b = eval(r, env)?;
            match c {
                '+' => Ok(a.wrapping_add(b)),
                '-' => Ok(a.wrapping_sub(b)),
                '*' => Ok(a.wrapping_mul(b)),
                '/' => {
                    if b == 0 {
                        Err("division by zero".into())
                    } else {
                        Ok(a.wrapping_div(b))
                    }
                }
                '%' => {
                    if b == 0 {
                        Err("division by zero".into())
                    } else {
                        Ok(a.wrapping_rem(b))
                    }
                }
                _ => {
                    if b < 0 {
                        Err("negative exponent".into())
                    } else {
                        let mut r: i64 = 1;
                        for _ in 0..b.min(200) {
                            r = r.wrapping_mul(a);
                        }
                        Ok(r)
                    }
                }
            }
        }
    }
}

fn tokenize(line: &str) -> Vec<Tok> {
    let b: Vec<char> = line.chars().collect();
    let mut v = Vec::new();
    let mut i = 0;
    while i < b.len() {
        let c = b[i];
        if c == ' ' {
            i += 1;
        } else if c.is_ascii_digit() {
            let s = i;
            while i < b.len() && b[i].is_ascii_digit() {
                i += 1;
            }
            v.push(Tok { k: K::Int, s: b[s..i].iter().collect(), col: s + 1 });
        } else if c.is_ascii_alphabetic() || c == '_' {
            let s = i;
            while i < b.len() && (b[i].is_ascii_alphanumeric() || b[i] == '_') {
                i += 1;
            }
            v.push(Tok { k: K::Name, s: b[s..i].iter().collect(), col: s + 1 });
        } else if "+-*/%^()=".contains(c) {
            v.push(Tok { k: K::Op(c), s: c.to_string(), col: i + 1 });
            i += 1;
        } else {
            v.push(Tok { k: K::Bad, s: c.to_string(), col: i + 1 });
            i += 1;
        }
    }
    v
}

fn run() {
    let mut inp = String::new();
    std::io::stdin().read_to_string(&mut inp).unwrap();
    let mut out = String::new();
    let mut env: HashMap<String, i64> = HashMap::new();
    let mut failed = false;
    let mut lines: Vec<&str> = inp.split('\n').collect();
    if let Some(l) = lines.last() {
        if l.is_empty() {
            lines.pop();
        }
    }
    for line in lines {
        if line.chars().all(|c| c == ' ') {
            continue;
        }
        let toks = tokenize(line);
        let mut p = P { t: toks, i: 0, len: line.chars().count() };
        let mut target: Option<String> = None;
        if p.t.len() >= 2 && p.t[0].k == K::Name && p.t[1].k == K::Op('=') {
            target = Some(p.t[0].s.clone());
            p.i = 2;
        }
        let res = match p.expr() {
            Ok(n) => {
                if p.i < p.t.len() {
                    Err(p.err())
                } else {
                    Ok(n)
                }
            }
            Err(e) => Err(e),
        };
        match res {
            Err(e) => {
                failed = true;
                out.push_str(&e);
                out.push('\n');
            }
            Ok(n) => {
                let mut f = String::new();
                form(&n, &mut f);
                match eval(&n, &env) {
                    Err(e) => {
                        failed = true;
                        out.push_str(&format!("error: {}\n", e));
                    }
                    Ok(v) => {
                        if let Some(t) = target {
                            out.push_str(&format!("{} := {} = {}\n", t, f, v));
                            env.insert(t, v);
                        } else {
                            out.push_str(&format!("{} = {}\n", f, v));
                        }
                    }
                }
            }
        }
    }
    std::io::stdout().write_all(out.as_bytes()).unwrap();
    std::io::stdout().flush().unwrap();
    if failed {
        std::process::exit(1);
    }
}

fn main() {
    let h = std::thread::Builder::new()
        .stack_size(256 * 1024 * 1024)
        .spawn(run)
        .unwrap();
    h.join().unwrap();
}
```