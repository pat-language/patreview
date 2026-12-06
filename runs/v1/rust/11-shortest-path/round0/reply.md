The approach is to run Dijkstra on the reversed graph from t, which gives dist-to-t for every vertex. Then I walk forward from s. At each vertex u, I move to the smallest-numbered v such that some edge u→v has weight w with w + dt[v] == dt[u]. Because all weights are at least 1, dt strictly decreases along the walk, so it terminates and never loops. Self-loops can never satisfy the condition since w > 0.

For each query:
- Run Dijkstra on the reverse graph from t.
- If dt[s] is infinite, print `unreachable`.
- Otherwise walk from s to t, choosing the minimum v at each step by scanning the outgoing edges of the current vertex. Each vertex is visited once, so the scan costs O(m) in total.

With q ≤ 10, n = 20000 and m = 100000, this is fast. Distances can reach about 2e10, so I use u64/i64.

I read the whole input at once and build the adjacency lists in CSR style, forward and reverse.


<invoke name="code">
```rust
use std::io::*;
use std::collections::BinaryHeap;
use std::cmp::Reverse;

fn main() {
    let mut s = String::new();
    stdin().read_to_string(&mut s).unwrap();
    let mut it = s.split_ascii_whitespace().map(|x| x.parse::<usize>().unwrap());
    let n = it.next().unwrap();
    let m = it.next().unwrap();
    let mut fw: Vec<Vec<(usize, u64)>> = vec![vec![]; n + 1];
    let mut rv: Vec<Vec<(usize, u64)>> = vec![vec![]; n + 1];
    for _ in 0..m {
        let u = it.next().unwrap();
        let v = it.next().unwrap();
        let w = it.next().unwrap() as u64;
        fw[u].push((v, w));
        rv[v].push((u, w));
    }
    let q = it.next().unwrap();
    let inf = u64::MAX;
    let mut out = String::new();
    for _ in 0..q {
        let src = it.next().unwrap();
        let t = it.next().unwrap();
        let mut dt = vec![inf; n + 1];
        dt[t] = 0;
        let mut h = BinaryHeap::new();
        h.push(Reverse((0u64, t)));
        while let Some(Reverse((d, u))) = h.pop() {
            if d > dt[u] {
                continue;
            }
            for &(v, w) in &rv[u] {
                let nd = d + w;
                if nd < dt[v] {
                    dt[v] = nd;
                    h.push(Reverse((nd, v)));
                }
            }
        }
        if dt[src] == inf {
            out.push_str("unreachable\n");
            continue;
        }
        let mut path = vec![src];
        let mut u = src;
        while u != t {
            let mut best = usize::MAX;
            for &(v, w) in &fw[u] {
                if dt[v] != inf && w + dt[v] == dt[u] && v < best {
                    best = v;
                }
            }
            u = best;
            path.push(u);
        }
        out.push_str(&format!("{}\t", dt[src]));
        let strs: Vec<String> = path.iter().map(|x| x.to_string()).collect();
        out.push_str(&strs.join(" "));
        out.push('\n');
    }
    stdout().write_all(out.as_bytes()).unwrap();
}
```