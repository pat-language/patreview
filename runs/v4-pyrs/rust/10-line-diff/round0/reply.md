```rust
use std::collections::HashMap;
use std::io::{Read, Write};

fn parse_num(s: &str) -> usize {
    let mut v: usize = 0;
    for ch in s.bytes() {
        v = v.saturating_mul(10).saturating_add((ch - b'0') as usize);
        if v > 1_000_000_000_000 {
            v = 1_000_000_000_000;
        }
    }
    v
}

fn norm(s: &str) -> String {
    let mut r = String::new();
    let mut prev = false;
    for ch in s.chars() {
        if ch == ' ' {
            if !prev {
                r.push(' ');
            }
            prev = true;
        } else {
            prev = false;
            r.push(ch);
        }
    }
    r
}

fn fmt_range(first_before: usize, len: usize) -> String {
    if len == 0 {
        format!("{},0", first_before)
    } else if len == 1 {
        format!("{}", first_before + 1)
    } else {
        format!("{},{}", first_before + 1, len)
    }
}

fn main() {
    let mut data = String::new();
    std::io::stdin().read_to_string(&mut data).unwrap();
    let mut lines: Vec<&str> = data.split('\n').collect();
    if let Some(l) = lines.last() {
        if l.is_empty() {
            lines.pop();
        }
    }
    let total = lines.len();
    let mut out = String::new();
    let mut pos = 0usize;
    let mut any_change = false;
    let mut error = false;
    while pos < total {
        let h = lines[pos];
        let parts: Vec<&str> = h.split(' ').collect();
        let valid = parts.len() == 4
            && !parts[0].is_empty()
            && parts[0].bytes().all(|b| b.is_ascii_digit())
            && !parts[1].is_empty()
            && parts[1].bytes().all(|b| b.is_ascii_digit())
            && parts[2].len() == 1
            && parts[2].bytes().all(|b| b.is_ascii_digit())
            && (parts[3] == "exact" || parts[3] == "squash");
        if !valid {
            out.push_str(&format!("error: line {}: bad header\n", pos + 1));
            error = true;
            break;
        }
        let n = parse_num(parts[0]);
        let m = parse_num(parts[1]);
        let c = (parts[2].as_bytes()[0] - b'0') as usize;
        let squash = parts[3] == "squash";
        let remaining = total - pos - 1;
        if n.saturating_add(m) > remaining {
            out.push_str(&format!("error: line {}: unexpected end of input\n", total + 1));
            error = true;
            break;
        }
        let a: Vec<&str> = lines[pos + 1..pos + 1 + n].to_vec();
        let b: Vec<&str> = lines[pos + 1 + n..pos + 1 + n + m].to_vec();
        pos += 1 + n + m;
        // ids
        let mut map: HashMap<String, u32> = HashMap::new();
        let mut get = |s: &str| -> u32 {
            let k = if squash { norm(s) } else { s.to_string() };
            let l = map.len() as u32;
            *map.entry(k).or_insert(l)
        };
        let ia: Vec<u32> = a.iter().map(|s| get(s)).collect();
        let ib: Vec<u32> = b.iter().map(|s| get(s)).collect();
        let w = m + 1;
        let mut dp = vec![0u32; (n + 1) * w];
        for i in (0..=n).rev() {
            for j in (0..=m).rev() {
                let v = if i == n {
                    (m - j) as u32
                } else if j == m {
                    (n - i) as u32
                } else {
                    let mut best = 1 + dp[(i + 1) * w + j];
                    let t = 1 + dp[i * w + j + 1];
                    if t < best {
                        best = t;
                    }
                    if ia[i] == ib[j] {
                        let t = dp[(i + 1) * w + j + 1];
                        if t < best {
                            best = t;
                        }
                    }
                    best
                };
                dp[i * w + j] = v;
            }
        }
        // ops: (type 0 keep,1 del,2 ins, ai, bj)
        let mut ops: Vec<(u8, usize, usize)> = Vec::new();
        let (mut i, mut j) = (0usize, 0usize);
        while i < n || j < m {
            let cur = dp[i * w + j];
            if i < n && j < m && ia[i] == ib[j] && dp[(i + 1) * w + j + 1] == cur {
                ops.push((0, i, j));
                i += 1;
                j += 1;
            } else if i < n && dp[(i + 1) * w + j] + 1 == cur {
                ops.push((1, i, j));
                i += 1;
            } else {
                ops.push((2, i, j));
                j += 1;
            }
        }
        let mut d = 0;
        let mut ins = 0;
        let mut k = 0;
        for o in &ops {
            match o.0 {
                0 => k += 1,
                1 => d += 1,
                _ => ins += 1,
            }
        }
        if d + ins > 0 {
            any_change = true;
        }
        // groups
        let changes: Vec<usize> = (0..ops.len()).filter(|&x| ops[x].0 != 0).collect();
        let mut gi = 0;
        while gi < changes.len() {
            let first = changes[gi];
            let mut last = first;
            gi += 1;
            while gi < changes.len() && changes[gi] - last - 1 <= 2 * c {
                last = changes[gi];
                gi += 1;
            }
            let s = first.saturating_sub(c);
            let e = std::cmp::min(ops.len(), last + 1 + c);
            let mut la = 0;
            let mut lb = 0;
            for o in &ops[s..e] {
                match o.0 {
                    0 => {
                        la += 1;
                        lb += 1;
                    }
                    1 => la += 1,
                    _ => lb += 1,
                }
            }
            out.push_str(&format!(
                "@@ -{} +{} @@\n",
                fmt_range(ops[s].1, la),
                fmt_range(ops[s].2, lb)
            ));
            for o in &ops[s..e] {
                match o.0 {
                    0 => {
                        out.push(' ');
                        out.push_str(a[o.1]);
                    }
                    1 => {
                        out.push('-');
                        out.push_str(a[o.1]);
                    }
                    _ => {
                        out.push('+');
                        out.push_str(b[o.2]);
                    }
                }
                out.push('\n');
            }
        }
        out.push_str(&format!("{} deleted, {} inserted, {} kept\n", d, ins, k));
    }
    std::io::stdout().write_all(out.as_bytes()).unwrap();
    let code = if error {
        2
    } else if any_change {
        1
    } else {
        0
    };
    std::process::exit(code);
}
```