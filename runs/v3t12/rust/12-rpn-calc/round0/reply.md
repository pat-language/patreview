```rust
use std::io::{self, Read, Write};

fn is_int(t: &str) -> bool {
    let d = t.strip_prefix('-').unwrap_or(t);
    !d.is_empty() && d.bytes().all(|c| c.is_ascii_digit())
}

fn eval(line: &str) -> Result<i64, String> {
    let mut st: Vec<i64> = Vec::new();
    for t in line.split(' ').filter(|s| !s.is_empty()) {
        match t {
            "+" | "-" | "*" | "/" | "%" => {
                if st.len() < 2 {
                    return Err("error: stack underflow".into());
                }
                let b = st.pop().unwrap();
                let a = st.pop().unwrap();
                let r = match t {
                    "+" => a.wrapping_add(b),
                    "-" => a.wrapping_sub(b),
                    "*" => a.wrapping_mul(b),
                    "/" => {
                        if b == 0 {
                            return Err("error: division by zero".into());
                        }
                        a.wrapping_div(b)
                    }
                    _ => {
                        if b == 0 {
                            return Err("error: division by zero".into());
                        }
                        a.wrapping_rem(b)
                    }
                };
                st.push(r);
            }
            "dup" => {
                if st.is_empty() {
                    return Err("error: stack underflow".into());
                }
                let v = *st.last().unwrap();
                st.push(v);
            }
            "drop" => {
                if st.is_empty() {
                    return Err("error: stack underflow".into());
                }
                st.pop();
            }
            "swap" => {
                if st.len() < 2 {
                    return Err("error: stack underflow".into());
                }
                let n = st.len();
                st.swap(n - 1, n - 2);
            }
            _ => {
                if is_int(t) {
                    match t.parse::<i64>() {
                        Ok(v) => st.push(v),
                        Err(_) => return Err(format!("error: bad token {}", t)),
                    }
                } else {
                    return Err(format!("error: bad token {}", t));
                }
            }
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
    io::stdin().read_to_string(&mut input).unwrap();
    let mut out = String::new();
    let mut any_err = false;
    for line in input.lines() {
        match eval(line) {
            Ok(v) => out.push_str(&format!("{}\n", v)),
            Err(e) => {
                any_err = true;
                out.push_str(&e);
                out.push('\n');
            }
        }
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
    std::process::exit(if any_err { 1 } else { 0 });
}
```