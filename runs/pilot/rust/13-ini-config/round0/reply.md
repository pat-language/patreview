```rust
use std::collections::BTreeMap;
use std::io::{Read, Write};

fn main() {
    let mut buf = Vec::new();
    std::io::stdin().read_to_end(&mut buf).unwrap();
    let input = String::from_utf8_lossy(&buf).to_string();
    let mut lines: Vec<&str> = input.split('\n').collect();
    if let Some(last) = lines.last() {
        if last.is_empty() {
            lines.pop();
        }
    }
    let blank = |c: char| c == ' ' || c == '\t';
    let mut sections: BTreeMap<String, BTreeMap<String, String>> = BTreeMap::new();
    let mut cur: Option<String> = None;
    let mut out = String::new();
    let mut errors = false;
    for (i, line) in lines.iter().enumerate() {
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
                cur = Some(name);
            } else {
                err = Some("syntax error".to_string());
            }
        } else if let Some(p) = t.find('=') {
            let key = t[..p].trim_matches(blank);
            let val = t[p + 1..].trim_matches(blank);
            if key.is_empty() || !key.chars().all(|c| c.is_ascii_alphanumeric() || c == '_') {
                err = Some("syntax error".to_string());
            } else if cur.is_none() {
                err = Some("key outside section".to_string());
            } else {
                let sec = sections.get_mut(cur.as_ref().unwrap()).unwrap();
                if sec.contains_key(key) {
                    err = Some(format!("duplicate key {}", key));
                } else if key.ends_with("_port") {
                    let mut ok = !val.is_empty() && val.chars().all(|c| c.is_ascii_digit());
                    if ok {
                        let mut v: u64 = 0;
                        for c in val.chars() {
                            v = (v * 10 + (c as u64 - 48)).min(1_000_000);
                        }
                        ok = (1..=65535).contains(&v);
                    }
                    if !ok {
                        err = Some(format!("invalid port value '{}'", val));
                    }
                } else if key.ends_with("_enabled") && val != "true" && val != "false" {
                    err = Some(format!("invalid boolean '{}'", val));
                }
                if err.is_none() {
                    sec.insert(key.to_string(), val.to_string());
                }
            }
        } else {
            err = Some("syntax error".to_string());
        }
        if let Some(e) = err {
            errors = true;
            out.push_str(&format!("line {}: {}\n", n, e));
        }
    }
    for (name, kv) in &sections {
        out.push_str(&format!("[{}]\n", name));
        for (k, v) in kv {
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