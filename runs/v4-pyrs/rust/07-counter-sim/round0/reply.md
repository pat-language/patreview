```rust
use std::io::*;
use std::fmt::Write as W;

fn num(s: &str) -> Option<i64> {
    if s.is_empty() || s.len() > 9 || !s.bytes().all(|c| c.is_ascii_digit()) {
        return None;
    }
    s.parse().ok()
}

struct C {
    t: i64,
    id: String,
    sv: i64,
    vip: bool,
    p: i64,
}

fn main() {
    let mut inp = String::new();
    stdin().read_to_string(&mut inp).unwrap();
    let mut lines: Vec<&str> = inp.split('\n').collect();
    if let Some(l) = lines.last() {
        if l.is_empty() {
            lines.pop();
        }
    }
    let err = |n: usize, m: &str| {
        println!("error line {}: {}", n, m);
        std::process::exit(2);
    };
    if lines.is_empty() {
        err(1, "bad header");
    }
    let h: Vec<&str> = lines[0].split(' ').filter(|s| !s.is_empty()).collect();
    if h.len() != 2 || h[0] != "counters" || h[1].is_empty() || !h[1].bytes().all(|c| c == b'R' || c == b'V') {
        err(1, "bad header");
    }
    let kinds: Vec<u8> = h[1].bytes().collect();
    let mut cs: Vec<C> = Vec::new();
    let mut seen = std::collections::HashSet::new();
    for (i, l) in lines.iter().enumerate().skip(1) {
        let n = i + 1;
        let tk: Vec<&str> = l.split(' ').filter(|s| !s.is_empty()).collect();
        if tk.len() != 5 {
            err(n, "bad fields");
        }
        let t = num(tk[0]);
        let sv = num(tk[2]);
        let p = num(tk[4]);
        let idok = !tk[1].is_empty() && tk[1].bytes().all(|c| c.is_ascii_lowercase() || c.is_ascii_digit());
        let clok = tk[3] == "vip" || tk[3] == "reg";
        if t.is_none() || sv.is_none() || p.is_none() || !idok || !clok || sv.unwrap() < 1 || p.unwrap() < 1 {
            err(n, "bad fields");
        }
        if seen.contains(tk[1]) {
            err(n, &format!("duplicate id {}", tk[1]));
        }
        if let Some(pr) = cs.last() {
            if t.unwrap() < pr.t {
                err(n, "unsorted arrival");
            }
        }
        seen.insert(tk[1].to_string());
        cs.push(C { t: t.unwrap(), id: tk[1].to_string(), sv: sv.unwrap(), vip: tk[3] == "vip", p: p.unwrap() });
    }
    let m = kinds.len();
    let mut end: Vec<Option<(i64, usize)>> = vec![None; m];
    let mut cnt = vec![0i64; m];
    let mut busy = vec![0i64; m];
    let mut waiting: Vec<usize> = Vec::new();
    let mut next = 0usize;
    let mut out = String::new();
    let (mut served, mut aband, mut wsum, mut maxq, mut last) = (0i64, 0i64, 0i64, 0usize, 0i64);
    loop {
        let mut t = i64::MAX;
        if next < cs.len() {
            t = t.min(cs[next].t);
        }
        for e in end.iter().flatten() {
            t = t.min(e.0);
        }
        for &w in &waiting {
            t = t.min(cs[w].t + cs[w].p);
        }
        if t == i64::MAX {
            break;
        }
        last = t;
        for c in 0..m {
            if let Some((e, ci)) = end[c] {
                if e == t {
                    writeln!(out, "{} depart {} {}", t, cs[ci].id, c + 1).unwrap();
                    end[c] = None;
                }
            }
        }
        let mut keep = Vec::new();
        for &w in &waiting {
            if cs[w].t + cs[w].p == t {
                writeln!(out, "{} abandon {}", t, cs[w].id).unwrap();
                aband += 1;
            } else {
                keep.push(w);
            }
        }
        waiting = keep;
        while next < cs.len() && cs[next].t == t {
            writeln!(out, "{} arrive {}", t, cs[next].id).unwrap();
            waiting.push(next);
            next += 1;
        }
        let mut order: Vec<usize> = waiting.iter().cloned().filter(|&w| cs[w].vip).collect();
        order.extend(waiting.iter().cloned().filter(|&w| !cs[w].vip));
        let mut started = std::collections::HashSet::new();
        for w in order {
            let mut pick = None;
            if cs[w].vip {
                pick = (0..m).find(|&c| kinds[c] == b'V' && end[c].is_none());
            }
            if pick.is_none() {
                pick = (0..m).find(|&c| kinds[c] == b'R' && end[c].is_none());
            }
            if let Some(c) = pick {
                end[c] = Some((t + cs[w].sv, w));
                cnt[c] += 1;
                busy[c] += cs[w].sv;
                served += 1;
                wsum += t - cs[w].t;
                started.insert(w);
                writeln!(out, "{} start {} {}", t, cs[w].id, c + 1).unwrap();
            }
        }
        waiting.retain(|w| !started.contains(w));
        maxq = maxq.max(waiting.len());
    }
    writeln!(out, "served {}", served).unwrap();
    writeln!(out, "abandoned {}", aband).unwrap();
    if served == 0 {
        writeln!(out, "mean wait -").unwrap();
    } else {
        let q = (wsum * 200 + served) / (2 * served);
        writeln!(out, "mean wait {}.{:02}", q / 100, q % 100).unwrap();
    }
    writeln!(out, "max queue {}", maxq).unwrap();
    writeln!(out, "end {}", last).unwrap();
    for c in 0..m {
        writeln!(out, "counter {} {} served {} busy {}", c + 1, kinds[c] as char, cnt[c], busy[c]).unwrap();
    }
    print!("{}", out);
}
```