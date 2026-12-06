```rust
use std::collections::BTreeMap;
use std::io::{Read, Write};

fn valid_key(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_')
}

fn valid_val(s: &str) -> Option<i128> {
    let d = s.strip_prefix('-').unwrap_or(s);
    if d.is_empty() || d.len() > 7 || !d.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    s.parse::<i128>().ok()
}

fn stat(key: &str, m: &BTreeMap<String, (i128, i128, i128)>) -> String {
    match m.get(key) {
        None => format!("{}\t0\tNA\tNA\n", key),
        Some(&(n, s, q)) => {
            let mean = s as f64 / n as f64;
            if n == 1 {
                format!("{}\t1\t{:.4}\tNA\n", key, mean)
            } else {
                let num = n * q - s * s;
                let var = num as f64 / (n * (n - 1)) as f64;
                format!("{}\t{}\t{:.4}\t{:.4}\n", key, n, mean, var)
            }
        }
    }
}

fn main() {
    let mut buf = Vec::new();
    std::io::stdin().read_to_end(&mut buf).unwrap();
    let text = String::from_utf8_lossy(&buf).into_owned();
    let mut m: BTreeMap<String, (i128, i128, i128)> = BTreeMap::new();
    let mut out = String::new();
    let mut bad = 0usize;
    for line in text.split('\n') {
        let toks: Vec<&str> = line.split(' ').filter(|t| !t.is_empty()).collect();
        if toks.is_empty() {
            continue;
        }
        if toks.len() == 2 {
            if toks[0] == "?" && valid_key(toks[1]) {
                out.push_str(&stat(toks[1], &m));
                continue;
            }
            if valid_key(toks[0]) {
                if let Some(v) = valid_val(toks[1]) {
                    let e = m.entry(toks[0].to_string()).or_insert((0, 0, 0));
                    e.0 += 1;
                    e.1 += v;
                    e.2 += v * v;
                    continue;
                }
            }
        }
        eprintln!("malformed line: {}", line);
        bad += 1;
    }
    out.push_str("== final\n");
    for k in m.keys() {
        out.push_str(&stat(k, &m));
    }
    out.push_str(&format!("malformed {}\n", bad));
    std::io::stdout().write_all(out.as_bytes()).unwrap();
}
```