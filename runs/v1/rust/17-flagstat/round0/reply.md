```rust
use std::io::{Read, Write};

fn parse_num(s: &str) -> Option<u64> {
    if s.is_empty() || !s.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    let mut v: u64 = 0;
    for b in s.bytes() {
        v = v.saturating_mul(10).saturating_add((b - b'0') as u64);
        if v > 1_000_000 {
            v = 1_000_000;
        }
    }
    Some(v)
}

fn main() {
    let mut data = Vec::new();
    std::io::stdin().read_to_end(&mut data).unwrap();
    let text = String::from_utf8_lossy(&data);

    let (mut total, mut mapped, mut primary, mut paired, mut proper) = (0u64, 0u64, 0u64, 0u64, 0u64);
    let (mut read1, mut read2, mut secondary, mut supp, mut dup, mut mapq30, mut malformed) =
        (0u64, 0u64, 0u64, 0u64, 0u64, 0u64, 0u64);

    for line in text.split('\n') {
        if line.is_empty() || line.starts_with('@') {
            continue;
        }
        let f: Vec<&str> = line.split('\t').collect();
        if f.len() < 11 {
            malformed += 1;
            continue;
        }
        let flag = match parse_num(f[1]) {
            Some(v) if v <= 4095 => v,
            _ => {
                malformed += 1;
                continue;
            }
        };
        let mapq = match parse_num(f[4]) {
            Some(v) if v <= 255 => v,
            _ => {
                malformed += 1;
                continue;
            }
        };
        total += 1;
        let is_mapped = flag & 0x4 == 0;
        if is_mapped {
            mapped += 1;
            if mapq >= 30 {
                mapq30 += 1;
            }
        }
        if flag & (0x4 | 0x100 | 0x800) == 0 {
            primary += 1;
        }
        if flag & 0x1 != 0 {
            paired += 1;
        }
        if flag & 0x2 != 0 {
            proper += 1;
        }
        if flag & 0x40 != 0 {
            read1 += 1;
        }
        if flag & 0x80 != 0 {
            read2 += 1;
        }
        if flag & 0x100 != 0 {
            secondary += 1;
        }
        if flag & 0x800 != 0 {
            supp += 1;
        }
        if flag & 0x400 != 0 {
            dup += 1;
        }
    }

    let pct = if total == 0 {
        "NA".to_string()
    } else {
        format!("{:.2}", 100.0 * mapped as f64 / total as f64)
    };

    let mut out = String::new();
    out.push_str(&format!("total\t{}\n", total));
    out.push_str(&format!("mapped\t{}\n", mapped));
    out.push_str(&format!("mapped_pct\t{}\n", pct));
    out.push_str(&format!("primary_mapped\t{}\n", primary));
    out.push_str(&format!("paired\t{}\n", paired));
    out.push_str(&format!("proper_pair\t{}\n", proper));
    out.push_str(&format!("read1\t{}\n", read1));
    out.push_str(&format!("read2\t{}\n", read2));
    out.push_str(&format!("secondary\t{}\n", secondary));
    out.push_str(&format!("supplementary\t{}\n", supp));
    out.push_str(&format!("duplicate\t{}\n", dup));
    out.push_str(&format!("mapq30\t{}\n", mapq30));
    out.push_str(&format!("malformed\t{}\n", malformed));
    std::io::stdout().write_all(out.as_bytes()).unwrap();
}
```