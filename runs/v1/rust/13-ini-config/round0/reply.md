```rust
use std::collections::BTreeMap;
use std::io::{Read, Write};

fn blank(c: char) -> bool {
    c == ' ' || c == '\t'
}

fn main() {
    let mut buf = Vec::new();
    std::io::stdin().read_to_end(&mut buf).unwrap();
    let input = String::from_utf8_lossy(&buf).into_owned();
    let mut pieces: Vec<&str> = input.split('\n').collect();
    if let Some(l) = pieces.last() {
        if l.is_empty() {
            pieces.pop();
        }
    }
    let mut out = String::new();
    let mut errors = false;
    let mut sections: BTreeMap<String, BTreeMap<String, String>> = BTreeMap::new();
    let mut current: Option<String> = None;

    for (i, line) in pieces.iter().enumerate() {
        let n = i + 1;
        let t = line.trim_matches(blank);
        if t.is_empty() || t.starts_with(';') || t.starts_with('#') {
            continue;
        }
        let mut err = |msg: String| {
            errors = true;
            out.push_str(&format!("line {}: {}\n", n, msg));
        };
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
                err("syntax error".to_string());
            }
            continue;
        }
        let pos = match t.find('=') {
            Some(p) => p,
            None => {
                err("syntax error".to_string());
                continue;
            }
        };
        let key = t[..pos].trim_matches(blank);
        let value = t[pos + 1..].trim_matches(blank);
        if key.is_empty() || !key.chars().all(|c| c.is_ascii_alphanumeric() || c == '_') {
            err("syntax error".to_string());
            continue;
        }
        let cur = match &current {
            Some(c) => c.clone(),
            None => {
                err("key outside section".to_string());
                continue;
            }
        };
        let sec = sections.get_mut(&cur).unwrap();
        if sec.contains_key(key) {
            err(format!("duplicate key {}", key));
            continue;
        }
        if key.ends_with("_port") {
            let ok = !value.is_empty()
                && value.bytes().all(|b| b.is_ascii_digit())
                && {
                    let mut v: u64 = 0;
                    for b in value.bytes() {
                        v = (v * 10 + (b - b'0') as u64).min(1_000_000);
                    }
                    (1..=65535).contains(&v)
                };
            if !ok {
                err(format!("invalid port value '{}'", value));
                continue;
            }
        }
        if key.ends_with("_enabled") && value != "true" && value != "false" {
            err(format!("invalid boolean '{}'", value));
            continue;
        }
        sec.insert(key.to_string(), value.to_string());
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