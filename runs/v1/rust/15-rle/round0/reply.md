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
        let mut n: u64 = 0;
        while i < line.len() && line[i].is_ascii_digit() {
            n = n.saturating_mul(10).saturating_add((line[i] - b'0') as u64);
            i += 1;
        }
        if i >= line.len() || !is_sym(line[i]) {
            return None;
        }
        let s = line[i];
        i += 1;
        for _ in 0..n {
            out.push(s);
        }
    }
    Some(out)
}

fn main() {
    let mut data = Vec::new();
    std::io::stdin().read_to_end(&mut data).unwrap();
    let mut lines: Vec<&[u8]> = data.split(|&b| b == b'\n').collect();
    if let Some(last) = lines.last() {
        if last.is_empty() {
            lines.pop();
        }
    }
    let stdout = std::io::stdout();
    let mut o = std::io::BufWriter::new(stdout.lock());
    if lines.is_empty() || (lines[0] != b"encode" && lines[0] != b"decode") {
        writeln!(o, "error: unknown mode").unwrap();
        o.flush().unwrap();
        drop(o);
        std::process::exit(2);
    }
    let enc = lines[0] == b"encode";
    let mut had_err = false;
    for l in &lines[1..] {
        let r = if enc { encode(l) } else { decode(l) };
        match r {
            Some(v) => {
                o.write_all(&v).unwrap();
                o.write_all(b"\n").unwrap();
            }
            None => {
                had_err = true;
                o.write_all(b"error\n").unwrap();
            }
        }
    }
    o.flush().unwrap();
    drop(o);
    std::process::exit(if had_err { 1 } else { 0 });
}
```