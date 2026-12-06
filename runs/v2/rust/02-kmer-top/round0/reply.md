Approach: encode each k-mer as a 2k-bit integer (A=0, C=1, G=2, T=3), keeping a rolling forward code and a rolling reverse-complement code. The complement of a base `b` is `3-b`. The canonical form is the smaller code, which matches ASCII ordering because A<C<G<T in both encodings. Counts go in an array of size 4^k (at most 16.7M `u32`s, about 64MB). Windows are reset at any `N`. Then I collect the nonzero entries, sort by count descending and code ascending, and print the first N.

Rolling update: `fwd = ((fwd << 2) | b) & mask`, and `rc = (rc >> 2) | ((3-b) << (2*(k-1)))`.

Input parsing: the first line is split on whitespace. Remaining lines are taken with `lines()`, and a trailing `\r` is trimmed in case one appears.

```rust
use std::io::{self, Read, Write};

fn main() {
    let mut s = String::new();
    io::stdin().read_to_string(&mut s).unwrap();
    let mut it = s.lines();
    let first = it.next().unwrap_or("");
    let mut p = first.split_whitespace();
    let k: usize = p.next().unwrap().parse().unwrap();
    let n: usize = p.next().unwrap().parse().unwrap();
    let size = 1usize << (2 * k);
    let mask = (size - 1) as u64;
    let mut counts = vec![0u32; size];
    let shift = 2 * (k - 1);
    for line in it {
        let line = line.trim_end_matches('\r');
        let mut fwd: u64 = 0;
        let mut rc: u64 = 0;
        let mut len = 0usize;
        for c in line.bytes() {
            let b = match c {
                b'A' => 0u64,
                b'C' => 1,
                b'G' => 2,
                b'T' => 3,
                _ => {
                    len = 0;
                    fwd = 0;
                    rc = 0;
                    continue;
                }
            };
            fwd = ((fwd << 2) | b) & mask;
            rc = (rc >> 2) | ((3 - b) << shift);
            len += 1;
            if len >= k {
                let canon = if fwd < rc { fwd } else { rc };
                counts[canon as usize] += 1;
            }
        }
    }
    let mut v: Vec<(u32, usize)> = Vec::new();
    for (i, &c) in counts.iter().enumerate() {
        if c > 0 {
            v.push((c, i));
        }
    }
    v.sort_by(|a, b| b.0.cmp(&a.0).then(a.1.cmp(&b.1)));
    let out = io::stdout();
    let mut o = io::BufWriter::new(out.lock());
    let letters = [b'A', b'C', b'G', b'T'];
    for &(c, code) in v.iter().take(n) {
        let mut buf = vec![0u8; k];
        for j in 0..k {
            let sh = 2 * (k - 1 - j);
            buf[j] = letters[(code >> sh) & 3];
        }
        o.write_all(&buf).unwrap();
        writeln!(o, "\t{}", c).unwrap();
    }
}
```