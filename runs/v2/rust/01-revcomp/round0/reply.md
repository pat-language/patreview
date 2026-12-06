```rust
use std::io::{self, Read, Write};

fn flush(out: &mut Vec<u8>, header: &Option<Vec<u8>>, seq: &Vec<u8>) {
    if let Some(h) = header {
        out.extend_from_slice(h);
        out.push(b'\n');
        let rc: Vec<u8> = seq
            .iter()
            .rev()
            .map(|&c| match c {
                b'A' => b'T',
                b'T' => b'A',
                b'C' => b'G',
                b'G' => b'C',
                b'a' => b't',
                b't' => b'a',
                b'c' => b'g',
                b'g' => b'c',
                other => other,
            })
            .collect();
        for chunk in rc.chunks(60) {
            out.extend_from_slice(chunk);
            out.push(b'\n');
        }
    }
}

fn main() {
    let mut data = Vec::new();
    io::stdin().read_to_end(&mut data).unwrap();
    let mut out = Vec::new();
    let mut header: Option<Vec<u8>> = None;
    let mut seq: Vec<u8> = Vec::new();
    for line in data.split(|&b| b == b'\n') {
        let line = if line.last() == Some(&b'\r') {
            &line[..line.len() - 1]
        } else {
            line
        };
        if line.is_empty() {
            continue;
        }
        if line[0] == b'>' {
            flush(&mut out, &header, &seq);
            seq.clear();
            header = Some(line.to_vec());
        } else {
            seq.extend_from_slice(line);
        }
    }
    flush(&mut out, &header, &seq);
    io::stdout().write_all(&out).unwrap();
}
```