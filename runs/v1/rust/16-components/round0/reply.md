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
    let mut it = s.split_ascii_whitespace().map(|x| x.parse::<usize>().unwrap());
    let n = it.next().unwrap();
    let mut p: Vec<usize> = (0..=n).collect();
    let mut sz = vec![1usize; n + 1];
    let mut mn: Vec<usize> = (0..=n).collect();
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
            let (big, small) = if sz[a] >= sz[b] { (a, b) } else { (b, a) };
            p[small] = big;
            sz[big] += sz[small];
            if mn[small] < mn[big] {
                mn[big] = mn[small];
            }
        }
    }
    let mut res: Vec<(usize, usize)> = Vec::new();
    for v in 1..=n {
        if find(&mut p, v) == v {
            res.push((sz[v], mn[v]));
        }
    }
    res.sort_by(|a, b| b.0.cmp(&a.0).then(a.1.cmp(&b.1)));
    let mut out = String::new();
    out.push_str(&format!("{}\n", res.len()));
    for (a, b) in res {
        out.push_str(&format!("{}\t{}\n", a, b));
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}
```