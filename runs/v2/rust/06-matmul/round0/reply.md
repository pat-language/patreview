```rust
use std::io::*;

fn dim(t: &str) -> Option<usize> {
    if t.is_empty() || !t.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    let v: usize = t.parse().ok()?;
    if v >= 1 { Some(v) } else { None }
}

fn entry(t: &str) -> Option<i64> {
    let d = t.strip_prefix('-').unwrap_or(t);
    if d.is_empty() || !d.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    t.parse().ok()
}

fn toks(l: &str) -> Vec<&str> {
    l.split(' ').filter(|s| !s.is_empty()).collect()
}

fn parse(s: &str) -> Option<(Vec<Vec<i64>>, Vec<Vec<i64>>)> {
    let mut lines: Vec<&str> = s.split('\n').collect();
    if s.ends_with('\n') {
        lines.pop();
    }
    let mut idx = 0;
    let mut mats = Vec::new();
    for _ in 0..2 {
        let l = lines.get(idx)?;
        idx += 1;
        let t = toks(l);
        if t.len() != 2 {
            return None;
        }
        let r = dim(t[0])?;
        let c = dim(t[1])?;
        let end = idx.checked_add(r)?;
        if end > lines.len() {
            return None;
        }
        let mut m = Vec::new();
        for _ in 0..r {
            let t = toks(lines[idx]);
            idx += 1;
            if t.len() != c {
                return None;
            }
            let mut row = Vec::with_capacity(c);
            for x in t {
                row.push(entry(x)?);
            }
            m.push(row);
        }
        mats.push(m);
    }
    if idx != lines.len() {
        return None;
    }
    let b = mats.pop().unwrap();
    let a = mats.pop().unwrap();
    Some((a, b))
}

fn main() {
    let mut buf = Vec::new();
    stdin().read_to_end(&mut buf).unwrap();
    let s = match String::from_utf8(buf) {
        Ok(s) => s,
        Err(_) => {
            println!("malformed input");
            std::process::exit(2);
        }
    };
    let (a, b) = match parse(&s) {
        Some(x) => x,
        None => {
            println!("malformed input");
            std::process::exit(2);
        }
    };
    let c = a[0].len();
    let p = b.len();
    if c != p {
        println!("dimension mismatch");
        std::process::exit(1);
    }
    let q = b[0].len();
    let mut out = String::new();
    for row in &a {
        let mut res = vec![0i64; q];
        for k in 0..c {
            let x = row[k];
            for j in 0..q {
                res[j] += x * b[k][j];
            }
        }
        let strs: Vec<String> = res.iter().map(|v| v.to_string()).collect();
        out.push_str(&strs.join(" "));
        out.push('\n');
    }
    print!("{}", out);
}
```