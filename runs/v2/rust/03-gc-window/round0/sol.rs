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
            if !b.is_ascii_whitespace() {
                seq.push(b);
            }
        }
    }
    let n = seq.len();
    let mut pre = vec![0usize; n + 1];
    for i in 0..n {
        let g = matches!(seq[i], b'G' | b'C' | b'g' | b'c') as usize;
        pre[i + 1] = pre[i] + g;
    }
    let mut out = String::new();
    let mut p = 0usize;
    while p + w <= n {
        let gc = pre[p + w] - pre[p];
        let f = gc as f64 / w as f64;
        out.push_str(&format!("{}\t{}\t{:.4}\n", p + 1, p + w, f));
        p += s;
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}
