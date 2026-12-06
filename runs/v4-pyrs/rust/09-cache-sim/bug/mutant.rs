use std::io::{Read, Write};

struct E {
    key: String,
    size: u64,
    ins: u64,
    last: u64,
    uses: u64,
}

fn num(t: &str) -> Option<u64> {
    if t.is_empty() || t.len() > 9 || !t.bytes().all(|c| c.is_ascii_digit()) {
        return None;
    }
    t.parse().ok()
}

fn keyok(t: &str) -> bool {
    !t.is_empty() && t.bytes().all(|c| c.is_ascii_alphanumeric() || c == b'_')
}

fn rank(p: u8, e: &E) -> (u64, u64) {
    match p {
        0 => (e.last, 0),
        1 => (e.uses, e.last),
        _ => (e.ins, 0),
    }
}

fn main() {
    let mut inp = String::new();
    std::io::stdin().read_to_string(&mut inp).unwrap();
    let mut out = String::new();
    let mut lines = inp.split('\n');
    let first = if inp.is_empty() { None } else { lines.next() };
    let mut pol = 0u8;
    let mut cap = 0u64;
    let mut ok = false;
    if let Some(h) = first {
        let t: Vec<&str> = h.split(' ').filter(|x| !x.is_empty()).collect();
        if t.len() == 3 && t[0] == "cache" {
            let p = match t[1] {
                "LRU" => Some(0),
                "LFU" => Some(1),
                "FIFO" => Some(2),
                _ => None,
            };
            if let (Some(p), Some(c)) = (p, num(t[2])) {
                if c >= 1 {
                    pol = p;
                    cap = c;
                    ok = true;
                }
            }
        }
    }
    if !ok {
        println!("error: bad header");
        std::process::exit(2);
    }
    let mut ents: Vec<E> = Vec::new();
    let (mut hits, mut miss, mut evs) = (0u64, 0u64, 0u64);
    let mut bad = false;
    let rest: Vec<&str> = lines.collect();
    let mut ln = 1u64;
    for (i, line) in rest.iter().enumerate() {
        ln = i as u64 + 2;
        // last empty piece after final newline
        if i == rest.len() - 1 && line.is_empty() {
            break;
        }
        let t: Vec<&str> = line.split(' ').filter(|x| !x.is_empty()).collect();
        if t.is_empty() {
            continue;
        }
        let mut valid = false;
        match t[0] {
            "GET" if t.len() == 2 && keyok(t[1]) => {
                valid = true;
                if let Some(e) = ents.iter_mut().find(|e| e.key == t[1]) {
                    e.uses += 1;
                    e.last = ln;
                    e.ins = ln;
                    hits += 1;
                    out += &format!("hit {}\n", t[1]);
                } else {
                    miss += 1;
                    out += &format!("miss {}\n", t[1]);
                }
            }
            "DEL" if t.len() == 2 && keyok(t[1]) => {
                valid = true;
                if let Some(p) = ents.iter().position(|e| e.key == t[1]) {
                    ents.remove(p);
                    out += &format!("deleted {}\n", t[1]);
                } else {
                    out += &format!("absent {}\n", t[1]);
                }
            }
            "STATS" if t.len() == 1 => {
                valid = true;
                let b: u64 = ents.iter().map(|e| e.size).sum();
                out += &format!(
                    "stats hits {} misses {} evictions {} items {} bytes {}\n",
                    hits, miss, evs, ents.len(), b
                );
            }
            "RESIZE" if t.len() == 2 => {
                if let Some(c) = num(t[1]).filter(|&c| c >= 1) {
                    valid = true;
                    cap = c;
                    loop {
                        let used: u64 = ents.iter().map(|e| e.size).sum();
                        if used <= cap {
                            break;
                        }
                        let p = (0..ents.len()).min_by_key(|&j| rank(pol, &ents[j])).unwrap();
                        let e = ents.remove(p);
                        evs += 1;
                        out += &format!("evict {}\n", e.key);
                    }
                    out += &format!("capacity {}\n", cap);
                }
            }
            "PUT" if t.len() == 3 && keyok(t[1]) => {
                if let Some(s) = num(t[2]).filter(|&s| s >= 1) {
                    valid = true;
                    let key = t[1];
                    let pos = ents.iter().position(|e| e.key == key);
                    if s > cap {
                        if let Some(p) = pos {
                            ents.remove(p);
                        }
                        out += &format!("reject {}\n", key);
                    } else {
                        let word;
                        if let Some(p) = pos {
                            let e = &mut ents[p];
                            e.size = s;
                            e.uses += 1;
                            e.last = ln;
                            word = "updated";
                        } else {
                            ents.push(E { key: key.to_string(), size: s, ins: ln, last: ln, uses: 1 });
                            word = "stored";
                        }
                        loop {
                            let used: u64 = ents.iter().map(|e| e.size).sum();
                            if used <= cap {
                                break;
                            }
                            let p = (0..ents.len())
                                .filter(|&j| ents[j].key != key)
                                .min_by_key(|&j| rank(pol, &ents[j]));
                            match p {
                                Some(p) => {
                                    let e = ents.remove(p);
                                    evs += 1;
                                    out += &format!("evict {}\n", e.key);
                                }
                                None => break,
                            }
                        }
                        out += &format!("{} {}\n", word, key);
                    }
                }
            }
            _ => {}
        }
        if !valid {
            bad = true;
            out += &format!("line {}: bad command\n", ln);
        }
    }
    let _ = ln;
    let used: u64 = ents.iter().map(|e| e.size).sum();
    out += "---\n";
    out += &format!("hits {}\nmisses {}\nevictions {}\nbytes {} of {}\n", hits, miss, evs, used, cap);
    if hits + miss == 0 {
        out += "hit ratio -\n";
    } else {
        let d = hits + miss;
        let n = hits * 10000;
        let q = (2 * n + d) / (2 * d);
        out += &format!("hit ratio {}.{:02}%\n", q / 100, q % 100);
    }
    ents.sort_by_key(|e| rank(pol, e));
    for e in &ents {
        out += &format!("{} {} {}\n", e.key, e.size, e.uses);
    }
    std::io::stdout().write_all(out.as_bytes()).unwrap();
    std::process::exit(if bad { 1 } else { 0 });
}
