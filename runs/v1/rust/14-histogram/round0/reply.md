```rust
use std::collections::HashMap;
use std::io::{Read, Write};

fn main() {
    let mut data = String::new();
    std::io::stdin().read_to_string(&mut data).unwrap();
    let mut lines: Vec<&str> = data.split('\n').collect();
    if let Some(l) = lines.last() {
        if l.is_empty() {
            lines.pop();
        }
    }
    let mut it = lines.into_iter();
    let b: i128 = it.next().unwrap_or("1").trim().parse().unwrap_or(1);
    let mut map: HashMap<i128, u128> = HashMap::new();
    let mut invalid = 0u64;
    for l in it {
        let digits = l.strip_prefix('-').unwrap_or(l);
        let ok = !digits.is_empty()
            && digits.len() <= 12
            && digits.bytes().all(|c| c.is_ascii_digit());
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
        let mn = *map.keys().min().unwrap();
        let mx = *map.keys().max().unwrap();
        let maxc = *map.values().max().unwrap();
        let mut k = mn;
        while k <= mx {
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
    std::io::stdout().write_all(out.as_bytes()).unwrap();
}
```