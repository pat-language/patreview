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
    let mut inp = String::new();
    io::stdin().read_to_string(&mut inp).unwrap();
    let table = b"FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG";
    let mut recs: Vec<(String, Vec<u8>)> = Vec::new();
    for line in inp.lines() {
        let line = line.trim_end_matches('\r');
        if let Some(h) = line.strip_prefix('>') {
            let id = h.split(|c| c == ' ' || c == '\t').next().unwrap_or("");
            recs.push((id.to_string(), Vec::new()));
        } else if !line.is_empty() {
            if let Some(r) = recs.last_mut() {
                r.1.extend_from_slice(line.trim().as_bytes());
            }
        }
    }
    let mut out = String::new();
    for (id, seq) in &recs {
        let n = seq.len();
        // (len, p, frame, s)
        let mut best: Option<(usize, usize, usize, usize)> = None;
        for f in 0..3 {
            let mut pending: Option<usize> = None;
            let mut i = f;
            while i + 3 <= n {
                let c = &seq[i..i + 3];
                if c == b"ATG" {
                    if pending.is_none() {
                        pending = Some(i);
                    }
                } else if c == b"TAA" || c == b"TAG" || c == b"TGA" {
                    if let Some(p) = pending {
                        let len = i + 3 - p;
                        let better = match best {
                            None => true,
                            Some((bl, bp, _, _)) => len > bl || (len == bl && p < bp),
                        };
                        if better {
                            best = Some((len, p, f, i));
                        }
                    }
                    pending = None;
                }
                i += 3;
            }
        }
        match best {
            None => out.push_str(&format!("{}\tnone\n", id)),
            Some((_, p, f, s)) => {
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
                    (s - p) / 3,
                    prot
                ));
            }
        }
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}
```