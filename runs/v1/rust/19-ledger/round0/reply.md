```rust
use std::collections::BTreeMap;
use std::io::{Read, Write};

fn valid_name(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_')
}

fn parse_amt(s: &str) -> Option<u128> {
    let b = s.as_bytes();
    let dot = s.find('.')?;
    if dot == 0 || b.len() - dot - 1 != 2 {
        return None;
    }
    if !b[..dot].iter().all(|c| c.is_ascii_digit()) {
        return None;
    }
    if !b[dot + 1..].iter().all(|c| c.is_ascii_digit()) {
        return None;
    }
    let mut v: u128 = 0;
    for &c in b[..dot].iter().chain(b[dot + 1..].iter()) {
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
    let mut inp = String::new();
    std::io::stdin().read_to_string(&mut inp).unwrap();
    let mut out = String::new();
    let mut acc: BTreeMap<String, u128> = BTreeMap::new();
    for (i, line) in inp.split('\n').enumerate() {
        let n = i + 1;
        let t: Vec<&str> = line.split(' ').filter(|x| !x.is_empty()).collect();
        if t.is_empty() {
            continue;
        }
        let bad = |out: &mut String| out.push_str(&format!("line {}: bad command\n", n));
        // syntax
        let (names, amt): (Vec<&str>, Option<u128>) = match (t[0], t.len()) {
            ("open", 2) | ("balance", 2) => (vec![t[1]], None),
            ("deposit", 3) | ("withdraw", 3) => match parse_amt(t[2]) {
                Some(a) => (vec![t[1]], Some(a)),
                None => {
                    bad(&mut out);
                    continue;
                }
            },
            ("transfer", 4) => match parse_amt(t[3]) {
                Some(a) => (vec![t[1], t[2]], Some(a)),
                None => {
                    bad(&mut out);
                    continue;
                }
            },
            _ => {
                bad(&mut out);
                continue;
            }
        };
        if !names.iter().all(|s| valid_name(s)) {
            bad(&mut out);
            continue;
        }
        let rej = |out: &mut String, m: &str| out.push_str(&format!("line {}: {}\n", n, m));
        if t[0] == "open" {
            if acc.contains_key(names[0]) {
                rej(&mut out, &format!("account exists {}", names[0]));
            } else {
                acc.insert(names[0].to_string(), 0);
            }
            continue;
        }
        if let Some(x) = names.iter().find(|s| !acc.contains_key(**s)) {
            rej(&mut out, &format!("unknown account {}", x));
            continue;
        }
        match t[0] {
            "balance" => {
                out.push_str(&format!("{} {}\n", names[0], fmt(acc[names[0]])));
            }
            "deposit" => {
                *acc.get_mut(names[0]).unwrap() += amt.unwrap();
            }
            "withdraw" => {
                let a = amt.unwrap();
                let b = acc.get_mut(names[0]).unwrap();
                if *b < a {
                    rej(&mut out, "insufficient funds");
                } else {
                    *b -= a;
                }
            }
            _ => {
                let a = amt.unwrap();
                if names[0] == names[1] {
                    rej(&mut out, "same account");
                } else if acc[names[0]] < a {
                    rej(&mut out, "insufficient funds");
                } else {
                    *acc.get_mut(names[0]).unwrap() -= a;
                    *acc.get_mut(names[1]).unwrap() += a;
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