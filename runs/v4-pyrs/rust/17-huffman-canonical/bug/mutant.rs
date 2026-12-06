use std::collections::{HashMap, HashSet};
use std::io::{Read, Write};

fn num(s: &str) -> Option<u64> {
    let b = s.as_bytes();
    if b.is_empty() || b.len() > 9 || !b.iter().all(|c| c.is_ascii_digit()) {
        return None;
    }
    if b.len() > 1 && b[0] == b'0' {
        return None;
    }
    s.parse().ok()
}

fn key(line: &str, k: &str) -> Option<u64> {
    let p: Vec<&str> = line.split(' ').collect();
    if p.len() == 2 && p[0] == k {
        num(p[1])
    } else {
        None
    }
}

fn canon(mut syms: Vec<(u32, u8)>) -> Vec<(u8, u32, u128)> {
    // syms: (len, sym)
    syms.sort_by(|a, b| a.0.cmp(&b.0).then(b.1.cmp(&a.1)));
    let mut res = Vec::new();
    let mut code: u128 = 0;
    let mut pl = 0u32;
    for (idx, &(l, s)) in syms.iter().enumerate() {
        if idx == 0 {
            code = 0;
        } else {
            code = (code + 1) << (l - pl);
        }
        pl = l;
        res.push((s, l, code));
    }
    res
}

fn main() {
    let mut inp = Vec::new();
    std::io::stdin().read_to_end(&mut inp).unwrap();
    let s = String::from_utf8_lossy(&inp).to_string();
    let mut lines: Vec<&str> = s.split('\n').collect();
    if let Some(l) = lines.last() {
        if l.is_empty() {
            lines.pop();
        }
    }
    let n = lines.len();
    let mut out = String::new();
    let mut malformed: Option<usize> = None;
    let mut failed = false;
    let mut i = 0;
    'main: while i < n {
        let line = lines[i];
        if line == "DECODE" {
            i += 1;
            if i >= n { malformed = Some(n + 1); break; }
            let k = match key(lines[i], "symbols") { Some(k) => k as usize, None => { malformed = Some(i + 1); break; } };
            i += 1;
            let mut ents: Vec<(u8, u32)> = Vec::new();
            for _ in 0..k {
                if i >= n { malformed = Some(n + 1); break 'main; }
                let p: Vec<&str> = lines[i].split(' ').collect();
                let ok = if p.len() == 2 {
                    match (num(p[0]), num(p[1])) {
                        (Some(a), Some(b)) if (a == 10 || (32..=126).contains(&a)) && (1..=32).contains(&b) => {
                            ents.push((a as u8, b as u32));
                            true
                        }
                        _ => false,
                    }
                } else { false };
                if !ok { malformed = Some(i + 1); break 'main; }
                i += 1;
            }
            if i >= n { malformed = Some(n + 1); break; }
            let nb = match key(lines[i], "bits") { Some(v) => v as usize, None => { malformed = Some(i + 1); break; } };
            i += 1;
            if i >= n { malformed = Some(n + 1); break; }
            let h: &str = {
                let p: Vec<&str> = lines[i].split(' ').collect();
                if p.len() == 2 && p[0] == "data"
                    && (p[1] == "-" || (!p[1].is_empty() && p[1].bytes().all(|c| c.is_ascii_digit() || (b'a'..=b'f').contains(&c))))
                {
                    p[1]
                } else { malformed = Some(i + 1); break; }
            };
            i += 1;
            // checks
            let mut seen = HashSet::new();
            for &(sy, _) in &ents {
                if !seen.insert(sy) {
                    out.push_str(&format!("error: duplicate symbol {}\n", sy));
                    failed = true;
                    continue 'main;
                }
            }
            let sum: u64 = ents.iter().map(|&(_, l)| 1u64 << (32 - l)).sum();
            if sum > (1u64 << 32) {
                out.push_str("error: oversubscribed code\n");
                failed = true;
                continue;
            }
            let hex: Vec<u8> = if h == "-" { vec![] } else { h.bytes().map(|c| if c.is_ascii_digit() { c - b'0' } else { c - b'a' + 10 }).collect() };
            if hex.len() != (nb + 3) / 4 {
                out.push_str("error: bit count mismatch\n");
                failed = true;
                continue;
            }
            let bit = |p: usize| -> u8 { (hex[p / 4] >> (3 - p % 4)) & 1 };
            if (nb..hex.len() * 4).any(|p| bit(p) == 1) {
                out.push_str("error: nonzero padding\n");
                failed = true;
                continue;
            }
            let codes = canon(ents.iter().map(|&(s, l)| (l, s)).collect());
            let mut cm: HashMap<(u32, u128), u8> = HashMap::new();
            let mut pre: HashSet<(u32, u128)> = HashSet::new();
            for &(sy, l, c) in &codes {
                cm.insert((l, c), sy);
                for pl in 1..l {
                    pre.insert((pl, c >> (l - pl)));
                }
            }
            let mut text = String::new();
            let mut acc: u128 = 0;
            let mut al = 0u32;
            for p in 0..nb {
                acc = (acc << 1) | bit(p) as u128;
                al += 1;
                if let Some(&sy) = cm.get(&(al, acc)) {
                    match sy {
                        b'\\' => text.push_str("\\\\"),
                        b'"' => text.push_str("\\\""),
                        10 => text.push_str("\\n"),
                        c => text.push(c as char),
                    }
                    acc = 0;
                    al = 0;
                } else if !pre.contains(&(al, acc)) {
                    out.push_str(&format!("error: invalid code at bit {}\n", p));
                    failed = true;
                    continue 'main;
                }
            }
            if al > 0 {
                out.push_str("error: truncated code\n");
                failed = true;
                continue;
            }
            out.push_str(&format!("text \"{}\"\n", text));
        } else if let Some(k) = key(line, "ENCODE") {
            let k = k as usize;
            if i + k >= n + 0 && i + k > n - 1 {
                // need lines i+1..=i+k
                if i + k > n - 1 { malformed = Some(n + 1); break; }
            }
            let mut text: Vec<u8> = Vec::new();
            for j in 0..k {
                text.extend_from_slice(lines[i + 1 + j].as_bytes());
                text.push(b'\n');
            }
            i += 1 + k;
            let mut cnt = [0u64; 256];
            for &b in &text { cnt[b as usize] += 1; }
            let mut lens: Vec<(u32, u8)> = Vec::new();
            let syms: Vec<usize> = (0..256).filter(|&c| cnt[c] > 0).collect();
            if syms.len() == 1 {
                lens.push((1, syms[0] as u8));
            } else if syms.len() > 1 {
                // nodes: (weight, order, id)
                let mut parent: Vec<usize> = vec![usize::MAX; syms.len()];
                let mut active: Vec<(u64, u64, usize)> = syms.iter().enumerate().map(|(id, &c)| (cnt[c], c as u64, id)).collect();
                let mut created = 0u64;
                while active.len() > 1 {
                    active.sort();
                    let a = active.remove(0);
                    let b = active.remove(0);
                    let id = parent.len();
                    parent.push(usize::MAX);
                    parent[a.2] = id;
                    parent[b.2] = id;
                    active.push((a.0 + b.0, 256 + created, id));
                    created += 1;
                }
                for (id, &c) in syms.iter().enumerate() {
                    let mut d = 0;
                    let mut x = id;
                    while parent[x] != usize::MAX { x = parent[x]; d += 1; }
                    lens.push((d, c as u8));
                }
            }
            let codes = canon(lens);
            out.push_str(&format!("symbols {}\n", codes.len()));
            let mut table: HashMap<u8, (u32, u128)> = HashMap::new();
            for &(sy, l, c) in &codes {
                let cs: String = (0..l).rev().map(|b| if (c >> b) & 1 == 1 { '1' } else { '0' }).collect();
                out.push_str(&format!("{} {} {}\n", sy, l, cs));
                table.insert(sy, (l, c));
            }
            let mut bits: Vec<u8> = Vec::new();
            for &b in &text {
                let (l, c) = table[&b];
                for x in (0..l).rev() { bits.push(((c >> x) & 1) as u8); }
            }
            out.push_str(&format!("bits {}\n", bits.len()));
            if bits.is_empty() {
                out.push_str("data -\n");
            } else {
                let mut h = String::new();
                for ch in bits.chunks(4) {
                    let mut v = 0u8;
                    for q in 0..4 { v = (v << 1) | if q < ch.len() { ch[q] } else { 0 }; }
                    h.push(std::char::from_digit(v as u32, 16).unwrap());
                }
                out.push_str(&format!("data {}\n", h));
            }
        } else {
            malformed = Some(i + 1);
            break;
        }
    }
    if let Some(l) = malformed {
        out.push_str(&format!("error: malformed line {}\n", l));
    }
    std::io::stdout().write_all(out.as_bytes()).unwrap();
    let code = if malformed.is_some() { 2 } else if failed { 1 } else { 0 };
    std::process::exit(code);
}
