```rust
use std::collections::BTreeMap;
use std::io::{self, Read, Write};

fn fmt(h: i64) -> String {
    let sign = if h < 0 { "-" } else { "" };
    let a = h.abs();
    format!("{}{}.{:02}", sign, a / 100, a % 100)
}

fn main() {
    let mut inp = String::new();
    io::stdin().read_to_string(&mut inp).unwrap();
    let mut map: BTreeMap<String, Vec<i64>> = BTreeMap::new();
    let mut skipped = 0;
    let mut pieces: Vec<&str> = inp.split('\n').collect();
    if let Some(l) = pieces.last() {
        if l.is_empty() {
            pieces.pop();
        }
    }
    for (i, line) in pieces.iter().enumerate() {
        if i == 0 || line.is_empty() {
            continue;
        }
        let parts: Vec<&str> = line.split(',').collect();
        let mut ok = false;
        if parts.len() == 2 {
            let key = parts[0];
            let val = parts[1];
            let digits = val.strip_prefix('-').unwrap_or(val);
            let key_ok = !key.is_empty()
                && key.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_');
            let val_ok = (1..=9).contains(&digits.len())
                && digits.bytes().all(|b| b.is_ascii_digit());
            if key_ok && val_ok {
                let v: i64 = val.parse().unwrap();
                map.entry(key.to_string()).or_default().push(v);
                ok = true;
            }
        }
        if !ok {
            eprintln!("malformed line {}: {}", i + 1, line);
            skipped += 1;
        }
    }
    let mut out = String::new();
    for (k, v) in map.iter_mut() {
        v.sort();
        let c = v.len() as i64;
        let sum: i64 = v.iter().sum();
        let n = sum * 100;
        let mut q = n / c;
        let r = n % c;
        if 2 * r.abs() >= c {
            q += if n < 0 { -1 } else { 1 };
        }
        let len = v.len();
        let med = if len % 2 == 1 {
            v[len / 2] * 100
        } else {
            (v[len / 2 - 1] + v[len / 2]) * 50
        };
        out.push_str(&format!("{}\t{}\t{}\t{}\n", k, c, fmt(q), fmt(med)));
    }
    out.push_str(&format!("skipped {}\n", skipped));
    io::stdout().write_all(out.as_bytes()).unwrap();
}
```