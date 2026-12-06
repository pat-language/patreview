```rust
use std::collections::BTreeMap;
use std::io::{Read, Write};

fn fmt(h: i64) -> String {
    let sign = if h < 0 { "-" } else { "" };
    let a = h.abs();
    format!("{}{}.{:02}", sign, a / 100, a % 100)
}

fn main() {
    let mut buf = Vec::new();
    std::io::stdin().read_to_end(&mut buf).unwrap();
    let text = String::from_utf8_lossy(&buf).into_owned();
    let mut pieces: Vec<&str> = text.split('\n').collect();
    if let Some(l) = pieces.last() {
        if l.is_empty() {
            pieces.pop();
        }
    }
    let mut map: BTreeMap<String, Vec<i64>> = BTreeMap::new();
    let mut skipped = 0;
    for line in pieces.iter().skip(1) {
        if line.is_empty() {
            continue;
        }
        let parts: Vec<&str> = line.split(',').collect();
        let mut ok = false;
        if parts.len() == 2 {
            let key = parts[0];
            let val = parts[1];
            let keyok = !key.is_empty()
                && key.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_');
            let digits = val.strip_prefix('-').unwrap_or(val);
            let valok = (1..=9).contains(&digits.len())
                && digits.bytes().all(|b| b.is_ascii_digit());
            if keyok && valok {
                let v: i64 = val.parse().unwrap();
                map.entry(key.to_string()).or_default().push(v);
                ok = true;
            }
        }
        if !ok {
            eprintln!("malformed line: {}", line);
            skipped += 1;
        }
    }
    let mut out = String::new();
    for (k, v) in map.iter_mut() {
        v.sort();
        let n = v.len() as i64;
        let sum: i64 = v.iter().sum();
        let num = sum * 100;
        let mean = if num >= 0 {
            (2 * num + n) / (2 * n)
        } else {
            -((2 * (-num) + n) / (2 * n))
        };
        let med = if v.len() % 2 == 1 {
            v[v.len() / 2] * 100
        } else {
            (v[v.len() / 2 - 1] + v[v.len() / 2]) * 50
        };
        out.push_str(&format!("{}\t{}\t{}\t{}\n", k, n, fmt(mean), fmt(med)));
    }
    out.push_str(&format!("skipped {}\n", skipped));
    std::io::stdout().write_all(out.as_bytes()).unwrap();
}
```