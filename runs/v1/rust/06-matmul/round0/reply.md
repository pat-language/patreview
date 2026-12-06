```rust
use std::io::{Read, Write};

fn dims(line: &str) -> Option<(usize, usize)> {
    let t: Vec<&str> = line.split(' ').filter(|s| !s.is_empty()).collect();
    if t.len() != 2 {
        return None;
    }
    let mut v = [0usize; 2];
    for i in 0..2 {
        if t[i].is_empty() || !t[i].bytes().all(|b| b.is_ascii_digit()) {
            return None;
        }
        let x: usize = t[i].parse().ok()?;
        if x < 1 {
            return None;
        }
        v[i] = x;
    }
    Some((v[0], v[1]))
}

fn row(line: &str, n: usize) -> Option<Vec<i64>> {
    let t: Vec<&str> = line.split(' ').filter(|s| !s.is_empty()).collect();
    if t.len() != n {
        return None;
    }
    let mut out = Vec::with_capacity(n);
    for s in t {
        let d = if let Some(rest) = s.strip_prefix('-') { rest } else { s };
        if d.is_empty() || !d.bytes().all(|b| b.is_ascii_digit()) {
            return None;
        }
        out.push(s.parse::<i64>().ok()?);
    }
    Some(out)
}

fn parse(lines: &[&str]) -> Option<(Vec<Vec<i64>>, usize, Vec<Vec<i64>>, usize, usize)> {
    let mut idx = 0;
    let (r, c) = dims(lines.get(idx)?)?;
    idx += 1;
    if lines.len() < idx || lines.len() - idx < r {
        return None;
    }
    let mut a = Vec::new();
    for _ in 0..r {
        a.push(row(lines[idx], c)?);
        idx += 1;
    }
    let (p, q) = dims(lines.get(idx)?)?;
    idx += 1;
    if lines.len() - idx < p {
        return None;
    }
    let mut b = Vec::new();
    for _ in 0..p {
        b.push(row(lines[idx], q)?);
        idx += 1;
    }
    if idx != lines.len() {
        return None;
    }
    Some((a, c, b, p, q))
}

fn main() {
    let mut data = Vec::new();
    std::io::stdin().read_to_end(&mut data).unwrap();
    let s = String::from_utf8_lossy(&data).into_owned();
    let mut lines: Vec<&str> = s.split('\n').collect();
    if let Some(l) = lines.last() {
        if l.is_empty() {
            lines.pop();
        }
    }
    let res = parse(&lines);
    match res {
        None => {
            println!("malformed input");
            std::process::exit(2);
        }
        Some((a, c, b, p, q)) => {
            if c != p {
                println!("dimension mismatch");
                std::process::exit(1);
            }
            let mut out = String::new();
            for ra in &a {
                let mut res = vec![0i64; q];
                for k in 0..c {
                    let x = ra[k];
                    for j in 0..q {
                        res[j] += x * b[k][j];
                    }
                }
                let strs: Vec<String> = res.iter().map(|v| v.to_string()).collect();
                out.push_str(&strs.join(" "));
                out.push('\n');
            }
            std::io::stdout().write_all(out.as_bytes()).unwrap();
        }
    }
}
```