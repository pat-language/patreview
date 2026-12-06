The program reads all of stdin as bytes and splits it into lines. Header lines (starting with `>`) are echoed as-is, and sequence lines for each record are collected. When a record ends, the sequence is reversed, complemented and printed in 60-character lines. A trailing `\r` is not stripped, because the input is specified as `\n`-terminated.

```rust
use std::io::{Read, Write};

fn comp(b: u8) -> u8 {
    match b {
        b'A' => b'T',
        b'T' => b'A',
        b'C' => b'G',
        b'G' => b'C',
        b'a' => b't',
        b't' => b'a',
        b'c' => b'g',
        b'g' => b'c',
        x => x,
    }
}

fn flush(out: &mut Vec<u8>, header: &mut Option<Vec<u8>>, seq: &mut Vec<u8>) {
    if let Some(h) = header.take() {
        out.extend_from_slice(&h);
        out.push(b'\n');
        let rc: Vec<u8> = seq.iter().rev().map(|&b| comp(b)).collect();
        for chunk in rc.chunks(60) {
            out.extend_from_slice(chunk);
            out.push(b'\n');
        }
    }
    seq.clear();
}

fn main() {
    let mut input = Vec::new();
    std::io::stdin().read_to_end(&mut input).unwrap();
    let mut out = Vec::new();
    let mut header: Option<Vec<u8>> = None;
    let mut seq: Vec<u8> = Vec::new();
    for line in input.split(|&b| b == b'\n') {
        if line.is_empty() {
            continue;
        }
        if line[0] == b'>' {
            flush(&mut out, &mut header, &mut seq);
            header = Some(line.to_vec());
        } else {
            seq.extend_from_slice(line);
        }
    }
    flush(&mut out, &mut header, &mut seq);
    std::io::stdout().write_all(&out).unwrap();
}
```