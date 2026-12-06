use std::io::{self, Read, Write};

fn main() {
    let mut s = String::new();
    io::stdin().read_to_string(&mut s).unwrap();
    let mut it = s.split('\n');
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
        let mut f: u64 = 0;
        let mut r: u64 = 0;
        let mut len = 0usize;
        for b in line.bytes() {
            let c = match b {
                b'A' => 0u64,
                b'C' => 1,
                b'G' => 2,
                b'T' => 3,
                _ => {
                    len = 0;
                    f = 0;
                    r = 0;
                    continue;
                }
            };
            f = ((f << 2) | c) & mask;
            r = (r >> 2) | ((3 - c) << shift);
            if len < k {
                len += 1;
            }
            if len >= k {
                let canon = if f < r { f } else { r };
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
        for i in 0..k {
            let sh = 2 * (k - 1 - i);
            buf[i] = letters[(code >> sh) & 3];
        }
        o.write_all(&buf).unwrap();
        writeln!(o, "\t{}", c).unwrap();
    }
}
