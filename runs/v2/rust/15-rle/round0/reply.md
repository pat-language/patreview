```rust
use std::io::{Read, Write};

fn is_sym(b: u8) -> bool {
    (33..=126).contains(&b) && !b.is_ascii_digit()
}

fn encode(line: &[u8]) -> Option<Vec<u8>> {
    if !line.iter().all(|&b| is_sym(b)) {
        return None;
    }
    let mut out = Vec::new();
    let mut i = 0;
    while i < line.len() {
        let mut j = i;
        while j < line.len() && line[j] == line[i] {
            j += 1;
        }
        out.extend_from_slice((j - i).to_string().as_bytes());
        out.push(line[i]);
        i = j;
    }
    Some(out)
}

fn decode(line: &[u8]) -> Option<Vec<u8>> {
    let mut out = Vec::new();
    let mut i = 0;
    while i < line.len() {
        if !(b'1'..=b'9').contains(&line[i]) {
            return None;
        }
        let mut n: usize = 0;
        while i < line.len() && line[i].is_ascii_digit() {
            n = n.checked_mul(10)?.checked_add((line[i] - b'0') as usize)?;
            i += 1;
        }
        if i >= line.len() || !is_sym(line[i]) {
            return None;
        }
        if n > 100_000_000 {
            return None;
        }
        for _ in 0..n {
            out.push(line[i]);
        }
        i += 1;
    }
    Some(out)
}

fn main() {
    let mut data = Vec::new();
    std::io::stdin().read_to_end(&mut data).unwrap();
    let mut lines: Vec<&[u8]> = data.split(|&b| b == b'\n').collect();
    if data.is_empty() || data.ends_with(b"\n") {
        lines.pop();
    }
    let mode = if lines.is_empty() { &b""[..] } else { lines[0] };
    let enc = match mode {
        b"encode" => true,
        b"decode" => false,
        _ => {
            println!("error: unknown mode");
            std::process::exit(2);
        }
    };
    let mut out = Vec::new();
    let mut any_err = false;
    for l in &lines[1..] {
        let r = if enc { encode(l) } else { decode(l) };
        match r {
            Some(v) => out.extend_from_slice(&v),
            None => {
                any_err = true;
                out.extend_from_slice(b"error");
            }
        }
        out.push(b'\n');
    }
    let so = std::io::stdout();
    let mut so = so.lock();
    so.write_all(&out).unwrap();
    so.flush().unwrap();
    std::process::exit(if any_err { 1 } else { 0 });
}
```