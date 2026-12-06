```rust
use std::io::{Read, Write};

fn eval(line: &str) -> Result<String, String> {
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
                let v = *st.last().unwrap();
                st.push(v);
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
            _ => {
                let digits = t.strip_prefix('-').unwrap_or(t);
                let ok = !digits.is_empty() && digits.bytes().all(|c| c.is_ascii_digit());
                if !ok {
                    return Err(format!("error: bad token {}", t));
                }
                match t.parse::<i64>() {
                    Ok(v) => st.push(v),
                    Err(_) => return Err(format!("error: bad token {}", t)),
                }
            }
        }
    }
    if st.len() == 1 {
        Ok(st[0].to_string())
    } else {
        Err(format!("error: stack has {} items", st.len()))
    }
}

fn main() {
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).unwrap();
    let mut out = String::new();
    let mut had_err = false;
    if !input.is_empty() {
        let body = input.strip_suffix('\n').unwrap_or(&input);
        for line in body.split('\n') {
            match eval(line) {
                Ok(s) => {
                    out.push_str(&s);
                }
                Err(e) => {
                    had_err = true;
                    out.push_str(&e);
                }
            }
            out.push('\n');
        }
    }
    std::io::stdout().write_all(out.as_bytes()).unwrap();
    std::process::exit(if had_err { 1 } else { 0 });
}
```