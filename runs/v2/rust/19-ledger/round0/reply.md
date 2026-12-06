```rust
use std::collections::BTreeMap;
use std::io::{Read, Write};

fn valid_acc(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|c| c.is_ascii_alphanumeric() || c == b'_')
}

fn parse_amt(s: &str) -> Option<u128> {
    let b = s.as_bytes();
    if b.len() < 4 {
        return None;
    }
    let n = b.len();
    if b[n - 3] != b'.' {
        return None;
    }
    let ip = &b[..n - 3];
    let fp = &b[n - 2..];
    if ip.is_empty() || !ip.iter().all(|c| c.is_ascii_digit()) || !fp.iter().all(|c| c.is_ascii_digit()) {
        return None;
    }
    let mut v: u128 = 0;
    for &c in ip.iter().chain(fp.iter()) {
        v = v.saturating_mul(10).saturating_add((c - b'0') as u128);
    }
    if v == 0 {
        None
    } else {
        Some(v)
    }
}

fn fmt(c: u128) -> String {
    format!("{}.{:02}", c / 100, c % 100)
}

fn main() {
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).unwrap();
    let mut out = String::new();
    let mut acc: BTreeMap<String, u128> = BTreeMap::new();

    for (i, line) in input.split('\n').enumerate() {
        let ln = i + 1;
        let t: Vec<&str> = line.split(' ').filter(|x| !x.is_empty()).collect();
        if t.is_empty() {
            continue;
        }
        let bad = |out: &mut String| out.push_str(&format!("line {}: bad command\n", ln));
        // (name count, has amount)
        let (names, has_amt) = match t[0] {
            "open" => (1, false),
            "deposit" => (1, true),
            "withdraw" => (1, true),
            "transfer" => (2, true),
            "balance" => (1, false),
            _ => {
                bad(&mut out);
                continue;
            }
        };
        if t.len() != 1 + names + if has_amt { 1 } else { 0 } {
            bad(&mut out);
            continue;
        }
        if !t[1..1 + names].iter().all(|s| valid_acc(s)) {
            bad(&mut out);
            continue;
        }
        let amt = if has_amt {
            match parse_amt(t[1 + names]) {
                Some(a) => a,
                None => {
                    bad(&mut out);
                    continue;
                }
            }
        } else {
            0
        };
        let rej = |out: &mut String, m: &str| out.push_str(&format!("line {}: {}\n", ln, m));
        if t[0] == "open" {
            if acc.contains_key(t[1]) {
                rej(&mut out, &format!("account exists {}", t[1]));
            } else {
                acc.insert(t[1].to_string(), 0);
            }
            continue;
        }
        let mut missing = false;
        for a in &t[1..1 + names] {
            if !acc.contains_key(*a) {
                rej(&mut out, &format!("unknown account {}", a));
                missing = true;
                break;
            }
        }
        if missing {
            continue;
        }
        match t[0] {
            "balance" => {
                out.push_str(&format!("{} {}\n", t[1], fmt(acc[t[1]])));
            }
            "deposit" => {
                let e = acc.get_mut(t[1]).unwrap();
                *e = e.saturating_add(amt);
            }
            "withdraw" => {
                let e = acc.get_mut(t[1]).unwrap();
                if *e < amt {
                    rej(&mut out, "insufficient funds");
                } else {
                    *e -= amt;
                }
            }
            _ => {
                if t[1] == t[2] {
                    rej(&mut out, "same account");
                } else if acc[t[1]] < amt {
                    rej(&mut out, "insufficient funds");
                } else {
                    *acc.get_mut(t[1]).unwrap() -= amt;
                    let e = acc.get_mut(t[2]).unwrap();
                    *e = e.saturating_add(amt);
                }
            }
        }
    }
    out.push_str("---\n");
    for (k, v) in &acc {
        out.push_str(&format!("{} {}\n", k, fmt(*v)));
    }
    std::io::stdout().write_all(out.as_bytes()).unwrap();
}
```