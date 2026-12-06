```rust
use std::collections::BTreeMap;
use std::io::{self, Read, Write};

fn main() {
    let mut data = Vec::new();
    io::stdin().read_to_end(&mut data).unwrap();
    let text = String::from_utf8_lossy(&data).into_owned();
    let mut lines: Vec<&str> = text.split('\n').collect();
    if let Some(l) = lines.last() {
        if l.is_empty() {
            lines.pop();
        }
    }
    if lines.is_empty() {
        println!("invalid 0");
        return;
    }
    let b: i128 = lines[0].trim().parse().unwrap_or(1);
    let mut map: BTreeMap<i128, u64> = BTreeMap::new();
    let mut invalid = 0u64;
    for l in &lines[1..] {
        let bytes = l.as_bytes();
        let digits = if !bytes.is_empty() && bytes[0] == b'-' {
            &bytes[1..]
        } else {
            bytes
        };
        let ok = !digits.is_empty() && digits.len() <= 12 && digits.iter().all(|c| c.is_ascii_digit());
        if !ok {
            eprintln!("invalid line: {:?}", l);
            invalid += 1;
            continue;
        }
        let x: i128 = l.parse().unwrap();
        *map.entry(x.div_euclid(b)).or_insert(0) += 1;
    }
    let mut out = String::new();
    if !map.is_empty() {
        let lo = *map.keys().next().unwrap();
        let hi = *map.keys().next_back().unwrap();
        let maxc = *map.values().max().unwrap();
        let mut k = lo;
        while k <= hi {
            let c = *map.get(&k).unwrap_or(&0);
            let n = (c * 40 / maxc) as usize;
            out.push_str(&format!(
                "{}\t{}\t{}\t{}\n",
                k * b,
                k * b + b - 1,
                c,
                "#".repeat(n)
            ));
            k += 1;
        }
    }
    out.push_str(&format!("invalid {}\n", invalid));
    io::stdout().write_all(out.as_bytes()).unwrap();
}
```