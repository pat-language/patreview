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
