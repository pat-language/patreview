```rust
use std::io::{self, Read, Write};

fn idx(c: u8) -> usize {
    match c {
        b'T' => 0,
        b'C' => 1,
        b'A' => 2,
        _ => 3,
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut recs: Vec<(String, Vec<u8>)> = Vec::new();
    for line in input.lines() {
        if let Some(h) = line.strip_prefix('>') {
            let id = h.split(|c| c == ' ' || c == '\t').next().unwrap_or("");
            recs.push((id.to_string(), Vec::new()));
        } else if !line.is_empty() {
            if let Some(r) = recs.last_mut() {
                r.1.extend_from_slice(line.trim_end().as_bytes());
            }
        }
    }
    let table = b"FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG";
    let mut out = String::new();
    for (id, seq) in &recs {
        let n = seq.len();
        // best: (len, p0, s0, frame)
        let mut best: Option<(usize, usize, usize, usize)> = None;
        for f in 0..3 {
            let mut start: Option<usize> = None;
            let mut i = f;
            while i + 3 <= n {
                let c = &seq[i..i + 3];
                if c == b"ATG" {
                    if start.is_none() {
                        start = Some(i);
                    }
                } else if c == b"TAA" || c == b"TAG" || c == b"TGA" {
                    if let Some(p) = start {
                        let len = i + 3 - p;
                        let better = match best {
                            None => true,
                            Some((bl, bp, _, _)) => len > bl || (len == bl && p < bp),
                        };
                        if better {
                            best = Some((len, p, i, f));
                        }
                        start = None;
                    }
                }
                i += 3;
            }
        }
        match best {
            None => out.push_str(&format!("{}\tnone\n", id)),
            Some((_, p, s, f)) => {
                let mut prot = String::new();
                let mut i = p;
                while i < s {
                    let k = 16 * idx(seq[i]) + 4 * idx(seq[i + 1]) + idx(seq[i + 2]);
                    prot.push(table[k] as char);
                    i += 3;
                }
                out.push_str(&format!(
                    "{}\t{}\t{}\t{}\t{}\t{}\n",
                    id,
                    f + 1,
                    p + 1,
                    s + 3,
                    prot.len(),
                    prot
                ));
            }
        }
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}
```