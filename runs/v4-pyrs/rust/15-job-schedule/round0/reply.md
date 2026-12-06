```rust
use std::collections::HashMap;
use std::io::*;

fn valid_name(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|c| c.is_ascii_alphanumeric() || c == b'_')
}
fn digits(s: &str, maxlen: usize) -> Option<u64> {
    if s.is_empty() || s.len() > maxlen || !s.bytes().all(|c| c.is_ascii_digit()) {
        return None;
    }
    s.parse::<u64>().ok()
}
fn fail(m: String) -> ! {
    println!("error: {}", m);
    std::process::exit(2);
}

fn can_reach(v: usize, s: usize, vis: &mut Vec<bool>, adj: &Vec<Vec<usize>>) -> bool {
    // v not visited
    let mut stack = vec![v];
    let mut seen = vis.clone();
    seen[v] = true;
    while let Some(u) = stack.pop() {
        for &w in &adj[u] {
            if w == s {
                return true;
            }
            if !seen[w] {
                seen[w] = true;
                stack.push(w);
            }
        }
    }
    false
}

fn main() {
    let mut inp = String::new();
    stdin().read_to_string(&mut inp).unwrap();
    let lines: Vec<&str> = inp.split('\n').collect();
    let hdr: Vec<&str> = lines[0].split(' ').filter(|x| !x.is_empty()).collect();
    let mut k = 0u64;
    let mut ok = hdr.len() == 2 && hdr[0] == "workers";
    if ok {
        match digits(hdr[1], 3) {
            Some(v) if v >= 1 => k = v,
            _ => ok = false,
        }
    }
    if !ok {
        fail("line 1: bad header".to_string());
    }
    let k = k as usize;
    // jobs: (line, name, dur, deps)
    let mut jobs: Vec<(usize, String, u64, Vec<String>)> = Vec::new();
    let mut names: HashMap<String, usize> = HashMap::new();
    for (i, l) in lines.iter().enumerate().skip(1) {
        let t: Vec<&str> = l.split(' ').filter(|x| !x.is_empty()).collect();
        if t.is_empty() {
            continue;
        }
        let n = i + 1;
        let mut good = t.len() >= 2 && valid_name(t[0]);
        let mut d = 0;
        if good {
            match digits(t[1], 9) {
                Some(v) if v >= 1 => d = v,
                _ => good = false,
            }
        }
        if good {
            good = t[2..].iter().all(|x| valid_name(x));
        }
        if !good {
            fail(format!("line {}: bad job", n));
        }
        if names.contains_key(t[0]) {
            fail(format!("line {}: duplicate job {}", n, t[0]));
        }
        names.insert(t[0].to_string(), jobs.len());
        jobs.push((n, t[0].to_string(), d, t[2..].iter().map(|x| x.to_string()).collect()));
    }
    if jobs.is_empty() {
        fail("no jobs".to_string());
    }
    for (n, name, _, deps) in &jobs {
        for (j, d) in deps.iter().enumerate() {
            if d == name {
                fail(format!("line {}: self dependency {}", n, name));
            }
            if !names.contains_key(d) {
                fail(format!("line {}: unknown dependency {}", n, d));
            }
            if deps[..j].contains(d) {
                fail(format!("line {}: repeated dependency {}", n, d));
            }
        }
    }
    // reindex sorted by name
    let cnt = jobs.len();
    let mut order: Vec<usize> = (0..cnt).collect();
    order.sort_by(|&a, &b| jobs[a].1.cmp(&jobs[b].1));
    let mut idx: HashMap<String, usize> = HashMap::new();
    for (p, &o) in order.iter().enumerate() {
        idx.insert(jobs[o].1.clone(), p);
    }
    let nm: Vec<String> = order.iter().map(|&o| jobs[o].1.clone()).collect();
    let dur: Vec<u64> = order.iter().map(|&o| jobs[o].2).collect();
    let mut adj: Vec<Vec<usize>> = order
        .iter()
        .map(|&o| jobs[o].3.iter().map(|d| idx[d]).collect())
        .collect();
    for a in adj.iter_mut() {
        a.sort();
    }
    let n = cnt;
    // cycle detection
    let mut s_opt = None;
    for v in 0..n {
        let vis = vec![false; n];
        let mut vv = vis.clone();
        // does v reach itself
        let mut found = false;
        let mut stack = vec![];
        let mut seen = vec![false; n];
        for &w in &adj[v] {
            if !seen[w] {
                seen[w] = true;
                stack.push(w);
            }
        }
        while let Some(u) = stack.pop() {
            if u == v {
                found = true;
                break;
            }
            for &w in &adj[u] {
                if !seen[w] {
                    seen[w] = true;
                    stack.push(w);
                }
            }
        }
        let _ = &mut vv;
        if found {
            s_opt = Some(v);
            break;
        }
    }
    if let Some(s) = s_opt {
        let mut vis = vec![false; n];
        vis[s] = true;
        let mut path = vec![s];
        let mut cur = s;
        loop {
            let mut next = None;
            for &w in &adj[cur] {
                if w == s {
                    next = Some(w);
                    break;
                }
                if !vis[w] && can_reach(w, s, &mut vis, &adj) {
                    next = Some(w);
                    break;
                }
            }
            let w = next.unwrap();
            path.push(w);
            if w == s {
                break;
            }
            vis[w] = true;
            cur = w;
        }
        let strs: Vec<&str> = path.iter().map(|&p| nm[p].as_str()).collect();
        fail(format!("cycle {}", strs.join(" -> ")));
    }
    // dependents
    let mut rev: Vec<Vec<usize>> = vec![vec![]; n];
    for v in 0..n {
        for &d in &adj[v] {
            rev[d].push(v);
        }
    }
    // topo
    let mut indeg: Vec<usize> = adj.iter().map(|a| a.len()).collect();
    let mut topo = vec![];
    let mut q: Vec<usize> = (0..n).filter(|&v| indeg[v] == 0).collect();
    while let Some(u) = q.pop() {
        topo.push(u);
        for &w in &rev[u] {
            indeg[w] -= 1;
            if indeg[w] == 0 {
                q.push(w);
            }
        }
    }
    let mut es = vec![0u64; n];
    let mut ef = vec![0u64; n];
    for &u in &topo {
        es[u] = adj[u].iter().map(|&d| ef[d]).max().unwrap_or(0);
        ef[u] = es[u] + dur[u];
    }
    let l = *ef.iter().max().unwrap();
    let mut lf = vec![0u64; n];
    let mut pri = vec![0u64; n];
    for &u in topo.iter().rev() {
        lf[u] = rev[u].iter().map(|&x| lf[x] - dur[x]).min().unwrap_or(l);
        pri[u] = dur[u] + rev[u].iter().map(|&x| pri[x]).max().unwrap_or(0);
    }
    let slack: Vec<u64> = (0..n).map(|v| lf[v] - ef[v]).collect();
    let mut out = String::new();
    // critical path
    let mut cur = (0..n).find(|&v| slack[v] == 0 && es[v] == 0).unwrap();
    let mut cp = vec![cur];
    while ef[cur] < l {
        let nx = rev[cur]
            .iter()
            .copied()
            .filter(|&x| slack[x] == 0 && es[x] == ef[cur])
            .min()
            .unwrap();
        cp.push(nx);
        cur = nx;
    }
    out += &format!("critical {}\n", l);
    let ps: Vec<&str> = cp.iter().map(|&p| nm[p].as_str()).collect();
    out += &format!("path {}\n", ps.join(" -> "));
    for v in 0..n {
        out += &format!("job {} es {} ef {} slack {}\n", nm[v], es[v], ef[v], slack[v]);
    }
    // schedule
    let mut rem: Vec<usize> = adj.iter().map(|a| a.len()).collect();
    let mut ready: Vec<usize> = (0..n).filter(|&v| rem[v] == 0).collect();
    let mut free = vec![true; k];
    let mut running: Vec<(u64, usize, usize)> = vec![]; // end, worker, job
    let mut res: Vec<(u64, usize, u64, usize)> = vec![]; // start, worker, end, job
    let mut busy = vec![0u64; k];
    let mut t = 0u64;
    loop {
        let mut i = 0;
        while i < running.len() {
            if running[i].0 == t {
                let (_, w, j) = running.swap_remove(i);
                free[w] = true;
                for &x in &rev[j] {
                    rem[x] -= 1;
                    if rem[x] == 0 {
                        ready.push(x);
                    }
                }
            } else {
                i += 1;
            }
        }
        while !ready.is_empty() {
            let w = match free.iter().position(|&f| f) {
                Some(w) => w,
                None => break,
            };
            let mut bi = 0;
            for i in 1..ready.len() {
                let a = ready[i];
                let b = ready[bi];
                if pri[a] > pri[b] || (pri[a] == pri[b] && a < b) {
                    bi = i;
                }
            }
            let j = ready.swap_remove(bi);
            free[w] = false;
            running.push((t + dur[j], w, j));
            res.push((t, w, t + dur[j], j));
            busy[w] += dur[j];
        }
        match running.iter().map(|r| r.0).min() {
            Some(m) => t = m,
            None => break,
        }
    }
    res.sort_by(|a, b| (a.0, a.1).cmp(&(b.0, b.1)));
    out += "schedule\n";
    let mut mk = 0;
    for r in &res {
        out += &format!("{} {} {} {}\n", nm[r.3], r.0, r.2, r.1 + 1);
        mk = mk.max(r.2);
    }
    out += &format!("makespan {}\n", mk);
    for w in 0..k {
        out += &format!("worker {} busy {}\n", w + 1, busy[w]);
    }
    print!("{}", out);
}
```