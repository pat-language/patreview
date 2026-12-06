```rust
use std::collections::BTreeMap;
use std::io::{Read, Write};

fn blank(c: char) -> bool {
    c == ' ' || c == '\t'
}

fn main() {
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).unwrap();
    let mut out = String::new();
    let mut sections: BTreeMap<String, BTreeMap<String, String>> = BTreeMap::new();
    let mut current: Option<String> = None;
    let mut errors = false;

    for (i, line) in input.split('\n').enumerate() {
        let n = i + 1;
        let t = line.trim_matches(blank);
        if t.is_empty() || t.starts_with(';') || t.starts_with('#') {
            continue;
        }
        let mut err: Option<String> = None;
        if t.starts_with('[') {
            let valid = t.len() >= 3
                && t.ends_with(']')
                && t[1..t.len() - 1]
                    .chars()
                    .all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '.');
            if valid {
                let name = t[1..t.len() - 1].to_string();
                sections.entry(name.clone()).or_default();
                current = Some(name);
            } else {
                err = Some("syntax error".to_string());
            }
        } else if let Some(p) = t.find('=') {
            let key = t[..p].trim_matches(blank);
            let val = t[p + 1..].trim_matches(blank);
            if key.is_empty() || !key.chars().all(|c| c.is_ascii_alphanumeric() || c == '_') {
                err = Some("syntax error".to_string());
            } else if let Some(cur) = &current {
                let sec = sections.get_mut(cur).unwrap();
                if sec.contains_key(key) {
                    err = Some(format!("duplicate key {}", key));
                } else if key.ends_with("_port") {
                    let ok = !val.is_empty()
                        && val.chars().all(|c| c.is_ascii_digit())
                        && {
                            let mut v: u64 = 0;
                            for c in val.bytes() {
                                v = (v * 10 + (c - b'0') as u64).min(1_000_000);
                            }
                            (1..=65535).contains(&v)
                        };
                    if !ok {
                        err = Some(format!("invalid port value '{}'", val));
                    }
                } else if key.ends_with("_enabled") && val != "true" && val != "false" {
                    err = Some(format!("invalid boolean '{}'", val));
                }
                if err.is_none() {
                    sec.insert(key.to_string(), val.to_string());
                }
            } else {
                err = Some("key outside section".to_string());
            }
        } else {
            err = Some("syntax error".to_string());
        }
        if let Some(e) = err {
            errors = true;
            out.push_str(&format!("line {}: {}\n", n, e));
        }
    }

    for (name, entries) in &sections {
        out.push_str(&format!("[{}]\n", name));
        for (k, v) in entries {
            out.push_str(&format!("{}={}\n", k, v));
        }
    }
    let so = std::io::stdout();
    let mut h = so.lock();
    h.write_all(out.as_bytes()).unwrap();
    h.flush().unwrap();
    if errors {
        std::process::exit(2);
    }
}
```