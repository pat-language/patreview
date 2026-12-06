```rust
use std::collections::BTreeMap;
use std::io::{Read, Write};

fn num(s: &str) -> Option<u128> {
    if s.is_empty() || !s.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    s.parse::<u128>().ok()
}

fn main() {
    let mut data = Vec::new();
    std::io::stdin().read_to_end(&mut data).unwrap();
    let text = String::from_utf8_lossy(&data).into_owned();
    let mut lines: Vec<&str> = text.split('\n').collect();
    if text.ends_with('\n') || text.is_empty() {
        lines.pop();
    }
    let mut map: BTreeMap<String, Vec<(u128, u128)>> = BTreeMap::new();
    let mut invalid = 0usize;
    for (i, line) in lines.iter().enumerate() {
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let f: Vec<&str> = line.split('\t').collect();
        let mut ok = false;
        if f.len() == 3 && !f[0].is_empty() && !f[0].contains(' ') {
            if let (Some(s), Some(e)) = (num(f[1]), num(f[2])) {
                if s <= e {
                    map.entry(f[0].to_string()).or_default().push((s, e));
                    ok = true;
                }
            }
        }
        if !ok {
            invalid += 1;
            eprintln!("line {}: invalid", i + 1);
        }
    }
    let mut out = String::new();
    for (chrom, v) in map.iter_mut() {
        v.sort();
        let mut cur = v[0];
        let mut n = 1usize;
        for &(s, e) in v.iter().skip(1) {
            if s <= cur.1 {
                if e > cur.1 {
                    cur.1 = e;
                }
                n += 1;
            } else {
                out.push_str(&format!("{}\t{}\t{}\t{}\n", chrom, cur.0, cur.1, n));
                cur = (s, e);
                n = 1;
            }
        }
        out.push_str(&format!("{}\t{}\t{}\t{}\n", chrom, cur.0, cur.1, n));
    }
    out.push_str(&format!("invalid {}\n", invalid));
    std::io::stdout().write_all(out.as_bytes()).unwrap();
}
```