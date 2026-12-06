use std::collections::{BTreeMap, BTreeSet, BinaryHeap};
use std::cmp::Reverse;
use std::io::{Read, Write};

fn main() {
    let mut data = Vec::new();
    std::io::stdin().read_to_end(&mut data).unwrap();
    let text = String::from_utf8_lossy(&data).to_string();
    let mut ids: BTreeMap<String, usize> = BTreeMap::new();
    let mut names: Vec<String> = Vec::new();
    let mut edges: BTreeSet<(usize, usize)> = BTreeSet::new();

    for (i, line) in text.split('\n').enumerate() {
        let toks: Vec<&str> = line
            .split(|c| c == ' ' || c == '\r' || c == '\t')
            .filter(|t| !t.is_empty())
            .collect();
        if toks.len() >= 3 {
            println!("invalid line {}", i + 1);
            std::process::exit(2);
        }
        let mut idx = Vec::new();
        for t in &toks {
            let id = if let Some(&v) = ids.get(*t) {
                v
            } else {
                let v = names.len();
                names.push(t.to_string());
                ids.insert(t.to_string(), v);
                v
            };
            idx.push(id);
        }
        if idx.len() == 2 {
            edges.insert((idx[0], idx[1]));
        }
    }

    let n = names.len();
    let mut adj = vec![Vec::new(); n];
    let mut indeg = vec![0usize; n];
    for &(a, b) in &edges {
        adj[a].push(b);
        indeg[b] += 1;
    }
    let mut heap = BinaryHeap::new();
    for i in 0..n {
        if indeg[i] == 0 {
            heap.push(Reverse((i, names[i].clone())));
        }
    }
    let mut out = String::new();
    let mut count = 0;
    while let Some(Reverse((i, name))) = heap.pop() {
        out.push_str(&name);
        out.push('\n');
        count += 1;
        for &j in &adj[i] {
            indeg[j] -= 1;
            if indeg[j] == 0 {
                heap.push(Reverse((j, names[j].clone())));
            }
        }
    }
    if count < n {
        println!("cycle");
        std::process::exit(1);
    }
    std::io::stdout().write_all(out.as_bytes()).unwrap();
}
