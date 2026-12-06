```rust
use std::collections::{BinaryHeap, HashMap, HashSet};
use std::cmp::Reverse;
use std::io::{Read, Write};

fn main() {
    let mut data = Vec::new();
    std::io::stdin().read_to_end(&mut data).unwrap();
    let text = String::from_utf8_lossy(&data).to_string();

    let mut ids: HashMap<String, usize> = HashMap::new();
    let mut names: Vec<String> = Vec::new();
    let mut edges: HashSet<(usize, usize)> = HashSet::new();

    fn get(
        s: &str,
        ids: &mut HashMap<String, usize>,
        names: &mut Vec<String>,
    ) -> usize {
        if let Some(&i) = ids.get(s) {
            return i;
        }
        let i = names.len();
        ids.insert(s.to_string(), i);
        names.push(s.to_string());
        i
    }

    for (ln, line) in text.split('\n').enumerate() {
        let toks: Vec<&str> = line.split(' ').filter(|t| !t.is_empty()).collect();
        if toks.len() >= 3 {
            println!("invalid line {}", ln + 1);
            std::process::exit(2);
        }
    }

    for line in text.split('\n') {
        let toks: Vec<&str> = line.split(' ').filter(|t| !t.is_empty()).collect();
        match toks.len() {
            1 => {
                get(toks[0], &mut ids, &mut names);
            }
            2 => {
                let a = get(toks[0], &mut ids, &mut names);
                let b = get(toks[1], &mut ids, &mut names);
                edges.insert((a, b));
            }
            _ => {}
        }
    }

    let n = names.len();
    let mut adj: Vec<Vec<usize>> = vec![Vec::new(); n];
    let mut indeg = vec![0usize; n];
    for &(a, b) in &edges {
        adj[a].push(b);
        indeg[b] += 1;
    }
    let mut heap = BinaryHeap::new();
    for i in 0..n {
        if indeg[i] == 0 {
            heap.push(Reverse((names[i].clone(), i)));
        }
    }
    let mut out = String::new();
    let mut count = 0;
    while let Some(Reverse((name, i))) = heap.pop() {
        count += 1;
        out.push_str(&name);
        out.push('\n');
        for &v in &adj[i] {
            indeg[v] -= 1;
            if indeg[v] == 0 {
                heap.push(Reverse((names[v].clone(), v)));
            }
        }
    }
    if count < n {
        println!("cycle");
        std::process::exit(1);
    }
    let so = std::io::stdout();
    let mut l = so.lock();
    l.write_all(out.as_bytes()).unwrap();
    l.flush().unwrap();
}
```