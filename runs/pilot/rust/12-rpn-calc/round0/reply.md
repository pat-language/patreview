```rust
use std::io::{self, Read, Write};

fn eval(line: &str) -> Result<i64, String> {
    let mut st: Vec<i64> = Vec::new();
    for t in line.split(' ').filter(|s| !s.is_empty()) {
        let b = t.as_bytes();
        let digits = if b[0] == b'-' { &b[1..] } else { b };
        if !digits.is_empty() && digits.iter().all(|c| c.is_ascii_digit()) {
            match t.parse::<i64>() {
                Ok(v) => st.push(v),
                Err(_) => return Err(format!("error: bad token {}", t)),
            }
            continue;
        }
        match t {
            "+" | "-" | "*" | "/" | "%" => {
                if st.len() < 2 {
                    return Err("error: stack underflow".to_string());
                }
                let y = st.pop().unwrap();
                let x = st.pop().unwrap();
                let r = match t {
                    "+" => x.wrapping_add(y),
                    "-" => x.wrapping_sub(y),
                    "*" => x.wrapping_mul(y),
                    "/" => {
                        if y == 0 {
                            return Err("error: division by zero".to_string());
                        }
                        x.wrapping_div(y)
                    }
                    _ => {
                        if y == 0 {
                            return Err("error: division by zero".to_string());
                        }
                        x.wrapping_rem(y)
                    }
                };
                st.push(r);
            }
            "dup" => {
                if st.is_empty() {
                    return Err("error: stack underflow".to_string());
                }
                let v = *st.last().unwrap();
                st.push(v);
            }
            "swap" => {
                if st.len() < 2 {
                    return Err("error: stack underflow".to_string());
                }
                let n = st.len();
                st.swap(n - 1, n - 2);
            }
            "drop" => {
                if st.is_empty() {
                    return Err("error: stack underflow".to_string());
                }
                st.pop();
            }
            _ => return Err(format!("error: bad token {}", t)),
        }
    }
    if st.len() == 1 {
        Ok(st[0])
    } else {
        Err(format!("error: stack has {} items", st.len()))
    }
}

fn main() {
    let mut buf = Vec::new();
    io::stdin().read_to_end(&mut buf).unwrap();
    let s = String::from_utf8_lossy(&buf).into_owned();
    let mut lines: Vec<&str> = s.split('\n').collect();
    if let Some(l) = lines.last() {
        if l.is_empty() {
            lines.pop();
        }
    }
    let mut out = String::new();
    let mut bad = false;
    for l in lines {
        match eval(l) {
            Ok(v) => out.push_str(&format!("{}\n", v)),
            Err(e) => {
                bad = true;
                out.push_str(&e);
                out.push('\n');
            }
        }
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
    std::process::exit(if bad { 1 } else { 0 });
}
```