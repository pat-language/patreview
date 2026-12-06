```rust
use std::io::{Read, Write};

fn parse_int(t: &str) -> Option<i64> {
    let b = t.as_bytes();
    let (neg, digits) = if !b.is_empty() && b[0] == b'-' {
        (true, &b[1..])
    } else {
        (false, b)
    };
    if digits.is_empty() || !digits.iter().all(|c| c.is_ascii_digit()) {
        return None;
    }
    let mut v: i64 = 0;
    for &c in digits {
        v = v.wrapping_mul(10).wrapping_add((c - b'0') as i64);
    }
    if neg {
        v = v.wrapping_neg();
    }
    Some(v)
}

fn eval(line: &str) -> Result<i64, String> {
    let mut st: Vec<i64> = Vec::new();
    for t in line.split(' ').filter(|s| !s.is_empty()) {
        match t {
            "+" | "-" | "*" | "/" | "%" => {
                if st.len() < 2 {
                    return Err("error: stack underflow".to_string());
                }
                let b = st.pop().unwrap();
                let a = st.pop().unwrap();
                let r = match t {
                    "+" => a.wrapping_add(b),
                    "-" => a.wrapping_sub(b),
                    "*" => a.wrapping_mul(b),
                    "/" => {
                        if b == 0 {
                            return Err("error: division by zero".to_string());
                        }
                        a.wrapping_div(b)
                    }
                    _ => {
                        if b == 0 {
                            return Err("error: division by zero".to_string());
                        }
                        a.wrapping_rem(b)
                    }
                };
                st.push(r);
            }
            "dup" => {
                if st.is_empty() {
                    return Err("error: stack underflow".to_string());
                }
                let x = *st.last().unwrap();
                st.push(x);
            }
            "drop" => {
                if st.is_empty() {
                    return Err("error: stack underflow".to_string());
                }
                st.pop();
            }
            "swap" => {
                if st.len() < 2 {
                    return Err("error: stack underflow".to_string());
                }
                let n = st.len();
                st.swap(n - 1, n - 2);
            }
            _ => match parse_int(t) {
                Some(v) => st.push(v),
                None => return Err(format!("error: bad token {}", t)),
            },
        }
    }
    if st.len() == 1 {
        Ok(st[0])
    } else {
        Err(format!("error: stack has {} items", st.len()))
    }
}

fn main() {
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).unwrap();
    let mut out = String::new();
    let mut any_err = false;
    if !input.is_empty() {
        let body = input.strip_suffix('\n').unwrap_or(&input);
        for line in body.split('\n') {
            match eval(line) {
                Ok(v) => out.push_str(&format!("{}\n", v)),
                Err(e) => {
                    any_err = true;
                    out.push_str(&e);
                    out.push('\n');
                }
            }
        }
    }
    std::io::stdout().write_all(out.as_bytes()).unwrap();
    std::process::exit(if any_err { 1 } else { 0 });
}
```