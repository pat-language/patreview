```rust
use std::io::{self, Read, Write};

fn parse_num(s: &str) -> Option<u64> {
    if s.is_empty() || !s.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    let mut v: u64 = 0;
    for b in s.bytes() {
        v = v.saturating_mul(10).saturating_add((b - b'0') as u64);
    }
    Some(v)
}

fn main() {
    let mut data = String::new();
    io::stdin().read_to_string(&mut data).unwrap();
    let (mut total, mut mapped, mut primary, mut paired, mut proper) = (0u64, 0u64, 0u64, 0u64, 0u64);
    let (mut r1, mut r2, mut sec, mut sup, mut dup, mut mq30, mut bad) =
        (0u64, 0u64, 0u64, 0u64, 0u64, 0u64, 0u64);
    for line in data.split('\n') {
        if line.is_empty() || line.starts_with('@') {
            continue;
        }
        let f: Vec<&str> = line.split('\t').collect();
        if f.len() < 11 {
            bad += 1;
            continue;
        }
        let flag = parse_num(f[1]).filter(|&v| v <= 4095);
        let mq = parse_num(f[4]).filter(|&v| v <= 255);
        let (flag, mq) = match (flag, mq) {
            (Some(a), Some(b)) => (a, b),
            _ => {
                bad += 1;
                continue;
            }
        };
        total += 1;
        let unm = flag & 0x4 != 0;
        if !unm {
            mapped += 1;
            if mq >= 30 {
                mq30 += 1;
            }
        }
        if flag & 0x4 == 0 && flag & 0x100 == 0 && flag & 0x800 == 0 {
            primary += 1;
        }
        if flag & 0x1 != 0 { paired += 1; }
        if flag & 0x2 != 0 { proper += 1; }
        if flag & 0x40 != 0 { r1 += 1; }
        if flag & 0x80 != 0 { r2 += 1; }
        if flag & 0x100 != 0 { sec += 1; }
        if flag & 0x800 != 0 { sup += 1; }
        if flag & 0x400 != 0 { dup += 1; }
    }
    let pct = if total == 0 {
        "NA".to_string()
    } else {
        format!("{:.2}", 100.0 * mapped as f64 / total as f64)
    };
    let mut o = String::new();
    let rows: Vec<(&str, String)> = vec![
        ("total", total.to_string()),
        ("mapped", mapped.to_string()),
        ("mapped_pct", pct),
        ("primary_mapped", primary.to_string()),
        ("paired", paired.to_string()),
        ("proper_pair", proper.to_string()),
        ("read1", r1.to_string()),
        ("read2", r2.to_string()),
        ("secondary", sec.to_string()),
        ("supplementary", sup.to_string()),
        ("duplicate", dup.to_string()),
        ("mapq30", mq30.to_string()),
        ("malformed", bad.to_string()),
    ];
    for (k, v) in rows {
        o.push_str(k);
        o.push('\t');
        o.push_str(&v);
        o.push('\n');
    }
    io::stdout().write_all(o.as_bytes()).unwrap();
}
```