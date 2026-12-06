```rust
use std::io::{self, Read, Write};

fn find(p: &mut Vec<usize>, mut x: usize) -> usize {
    while p[x] != x {
        p[x] = p[p[x]];
        x = p[x];
    }
    x
}

fn main() {
    let mut s = String::new();
    io::stdin().read_to_string(&mut s).unwrap();
    let mut it = s.split_ascii_whitespace().map(|t| t.parse::<usize>().unwrap());
    let n = it.next().unwrap();
    let mut p: Vec<usize> = (0..=n).collect();
    loop {
        let u = match it.next() {
            Some(v) => v,
            None => break,
        };
        let v = match it.next() {
            Some(v) => v,
            None => break,
        };
        let a = find(&mut p, u);
        let b = find(&mut p, v);
        if a != b {
            p[a] = b;
        }
    }
    let mut size = vec![0usize; n + 1];
    let mut mn = vec![usize::MAX; n + 1];
    for v in 1..=n {
        let r = find(&mut p, v);
        size[r] += 1;
        if v < mn[r] {
            mn[r] = v;
        }
    }
    let mut comps: Vec<(usize, usize)> = Vec::new();
    for v in 1..=n {
        if size[v] > 0 {
            comps.push((size[v], mn[v]));
        }
    }
    comps.sort_by(|a, b| b.0.cmp(&a.0).then(a.1.cmp(&b.1)));
    let mut out = String::new();
    out.push_str(&format!("{}\n", comps.len()));
    for (sz, m) in comps {
        out.push_str(&format!("{}\t{}\n", sz, m));
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}
```