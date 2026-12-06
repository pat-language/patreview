Approach: read all input, parse W and S from the first line, concatenate the remaining lines into one sequence, build a prefix sum of GC counts, and emit one line per window.

For rounding, the GC fraction is count/W, and Rust's `{:.4}` formatting of an f64 is correctly rounded. The task guarantees no exact ties, so this matches the expected output.

I strip `\r` defensively in case any lines carry it, and only keep alphabetic bytes in the sequence.

```rust
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut lines = input.split('\n');
    let first = lines.next().unwrap_or("");
    let mut it = first.split_whitespace();
    let w: usize = it.next().and_then(|x| x.parse().ok()).unwrap_or(1);
    let s: usize = it.next().and_then(|x| x.parse().ok()).unwrap_or(1);
    let mut seq: Vec<u8> = Vec::new();
    for l in lines {
        for &b in l.as_bytes() {
            if b.is_ascii_alphabetic() {
                seq.push(b);
            }
        }
    }
    let l = seq.len();
    let mut pre = vec![0usize; l + 1];
    for i in 0..l {
        let g = matches!(seq[i], b'G' | b'C' | b'g' | b'c') as usize;
        pre[i + 1] = pre[i] + g;
    }
    let mut out = String::new();
    let mut p = 0usize;
    while p + w <= l {
        let c = pre[p + w] - pre[p];
        let f = c as f64 / w as f64;
        out.push_str(&format!("{}\t{}\t{:.4}\n", p + 1, p + w, f));
        p += s;
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}
```