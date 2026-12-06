```rust
use std::collections::BTreeMap;
use std::io::{Read, Write};

fn fmt_ratio(num: i128, den: i128) -> String {
    let neg = num < 0;
    let a = num.abs();
    let r = (a * 20000 + den) / (2 * den);
    let mut s = String::new();
    if neg && r > 0 {
        s.push('-');
    }
    s.push_str(&format!("{}.{:04}", r / 10000, r % 10000));
    s
}

fn stat_line(key: &str, st: Option<&(i128, i128, i128)>) -> String {
    match st {
        None => format!("{}\t0\tNA\tNA\n", key),
        Some(&(n, s, q)) => {
            let mean = fmt_ratio(s, n);
            let var = if n >= 2 {
                fmt_ratio(n * q - s * s, n * (n - 1))
            } else {
                "NA".to_string()
            };
            format!("{}\t{}\t{}\t{}\n", key, n, mean, var)
        }
    }
}

fn valid_key(t: &str) -> bool {
    !t.is_empty() && t.bytes().all(|c| c.is_ascii_alphanumeric() || c == b'_')
}

fn parse_val(t: &str) -> Option<i128> {
    let (neg, d) = match t.strip_prefix('-') {
        Some(r) => (true, r),
        None => (false, t),
    };
    if d.is_empty() || d.len() > 7 || !d.bytes().all(|c| c.is_ascii_digit()) {
        return None;
    }
    let v: i128 = d.parse().ok()?;
    Some(if neg { -v } else { v })
}

fn main() {
    let mut buf = Vec::new();
    std::io::stdin().read_to_end(&mut buf).unwrap();
    let text = String::from_utf8_lossy(&buf);
    let mut map: BTreeMap<String, (i128, i128, i128)> = BTreeMap::new();
    let mut out = String::new();
    let mut bad = 0usize;
    for line in text.split('\n') {
        let toks: Vec<&str> = line.split(' ').filter(|t| !t.is_empty()).collect();
        if toks.is_empty() {
            continue;
        }
        if toks.len() == 2 {
            if toks[0] == "?" && valid_key(toks[1]) {
                out.push_str(&stat_line(toks[1], map.get(toks[1])));
                continue;
            }
            if valid_key(toks[0]) {
                if let Some(v) = parse_val(toks[1]) {
                    let e = map.entry(toks[0].to_string()).or_insert((0, 0, 0));
                    e.0 += 1;
                    e.1 += v;
                    e.2 += v * v;
                    continue;
                }
            }
        }
        bad += 1;
        eprintln!("malformed line: {}", line);
    }
    out.push_str("== final\n");
    for (k, v) in &map {
        out.push_str(&stat_line(k, Some(v)));
    }
    out.push_str(&format!("malformed {}\n", bad));
    std::io::stdout().write_all(out.as_bytes()).unwrap();
}
```