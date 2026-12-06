```rust
use std::io::{Read, Write};

fn main() {
    let mut data = Vec::new();
    std::io::stdin().read_to_end(&mut data).unwrap();
    let mut lines: Vec<&[u8]> = data.split(|&b| b == b'\n').collect();
    if let Some(l) = lines.last() {
        if l.is_empty() {
            lines.pop();
        }
    }
    if lines.is_empty() {
        return;
    }
    let first = String::from_utf8_lossy(lines[0]).to_string();
    let mut it = first.split_whitespace();
    let minlen: i128 = it.next().and_then(|s| s.parse().ok()).unwrap_or(0);
    let minq: i128 = it.next().and_then(|s| s.parse().ok()).unwrap_or(0);

    let out = std::io::stdout();
    let mut out = std::io::BufWriter::new(out.lock());
    let rest = &lines[1..];
    let mut r = 0usize;
    let mut idx = 0usize;
    let mut kept = 0usize;
    while idx < rest.len() {
        r += 1;
        let ok;
        if idx + 4 > rest.len() {
            ok = false;
        } else {
            let h = rest[idx];
            let s = rest[idx + 1];
            let p = rest[idx + 2];
            let q = rest[idx + 3];
            ok = h.first() == Some(&b'@')
                && s.iter().all(|c| matches!(c, b'A' | b'C' | b'G' | b'T' | b'N'))
                && p.first() == Some(&b'+')
                && q.len() == s.len()
                && q.iter().all(|&c| (33..=126).contains(&c));
            if ok {
                let l = s.len() as i128;
                let sum: i128 = q.iter().map(|&c| c as i128 - 33).sum();
                if l >= minlen && sum >= minq * l {
                    out.write_all(h).unwrap();
                    out.write_all(b"\n").unwrap();
                    out.write_all(s).unwrap();
                    out.write_all(b"\n+\n").unwrap();
                    out.write_all(q).unwrap();
                    out.write_all(b"\n").unwrap();
                    kept += 1;
                }
            }
        }
        if !ok {
            out.flush().unwrap();
            eprintln!("error: malformed record {}", r);
            std::process::exit(2);
        }
        idx += 4;
    }
    out.flush().unwrap();
    eprintln!("kept {} of {} records", kept, r);
}
```