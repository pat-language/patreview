Approach: for each query, run Dijkstra on the reverse graph from t to get dist-to-t for every vertex. Then walk from s: at the current vertex u, among edges u→v with w + dist[v] == dist[u], pick the smallest v. Since all weights are at least 1, every step strictly decreases dist, so the walk terminates and never loops. Self-loops never satisfy the condition because w ≥ 1.

Details:
- Distances use u64, with INF as u64::MAX.
- The reverse graph is stored as CSR-style adjacency. The forward adjacency is a plain Vec of Vec.
- Parsing reads all of stdin and splits on whitespace.
- Output is built into a String and printed once, with a tab between the distance and the path.

```rust
use std::collections::BinaryHeap;
use std::cmp::Reverse;
use std::io::{self, Read, Write};

fn main() {
    let mut inp = String::new();
    io::stdin().read_to_string(&mut inp).unwrap();
    let mut it = inp.split_ascii_whitespace().map(|x| x.parse::<usize>().unwrap());
    let n = it.next().unwrap();
    let m = it.next().unwrap();
    let mut fwd: Vec<Vec<(usize, u64)>> = vec![Vec::new(); n + 1];
    let mut rev: Vec<Vec<(usize, u64)>> = vec![Vec::new(); n + 1];
    for _ in 0..m {
        let u = it.next().unwrap();
        let v = it.next().unwrap();
        let w = it.next().unwrap() as u64;
        fwd[u].push((v, w));
        rev[v].push((u, w));
    }
    let q = it.next().unwrap();
    let mut out = String::new();
    for _ in 0..q {
        let s = it.next().unwrap();
        let t = it.next().unwrap();
        let inf = u64::MAX;
        let mut dist = vec![inf; n + 1];
        dist[t] = 0;
        let mut h = BinaryHeap::new();
        h.push(Reverse((0u64, t)));
        while let Some(Reverse((d, u))) = h.pop() {
            if d > dist[u] {
                continue;
            }
            for &(p, w) in &rev[u] {
                let nd = d + w;
                if nd < dist[p] {
                    dist[p] = nd;
                    h.push(Reverse((nd, p)));
                }
            }
        }
        if dist[s] == inf {
            out.push_str("unreachable\n");
            continue;
        }
        out.push_str(&dist[s].to_string());
        out.push('\t');
        let mut cur = s;
        out.push_str(&cur.to_string());
        while cur != t {
            let mut best = usize::MAX;
            for &(v, w) in &fwd[cur] {
                if dist[v] != inf && w + dist[v] == dist[cur] && v < best {
                    best = v;
                }
            }
            cur = best;
            out.push(' ');
            out.push_str(&cur.to_string());
        }
        out.push('\n');
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}
```