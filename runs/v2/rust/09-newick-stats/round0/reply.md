```rust
use std::io::{Read, Write};

struct P<'a> {
    b: &'a [u8],
    i: usize,
    sum: u128,
}

impl<'a> P<'a> {
    fn peek(&self) -> Option<u8> {
        self.b.get(self.i).copied()
    }
    fn name(&mut self) {
        while let Some(c) = self.peek() {
            if c.is_ascii_alphanumeric() || c == b'_' {
                self.i += 1;
            } else {
                break;
            }
        }
    }
    fn digits(&mut self) -> Option<&'a [u8]> {
        let s = self.i;
        while let Some(c) = self.peek() {
            if c.is_ascii_digit() {
                self.i += 1;
            } else {
                break;
            }
        }
        if self.i == s {
            None
        } else {
            Some(&self.b[s..self.i])
        }
    }
    fn length(&mut self) -> Option<()> {
        if self.peek() == Some(b':') {
            self.i += 1;
            let ip = self.digits()?;
            let mut v: u128 = 0;
            for &c in ip {
                v = v.saturating_mul(10).saturating_add((c - b'0') as u128);
            }
            v = v.saturating_mul(1000);
            if self.peek() == Some(b'.') {
                self.i += 1;
                let fp = self.digits()?;
                let mut f: u128 = 0;
                for k in 0..3 {
                    f = f * 10 + if k < fp.len() { (fp[k] - b'0') as u128 } else { 0 };
                }
                v = v.saturating_add(f);
            }
            self.sum = self.sum.saturating_add(v);
        }
        Some(())
    }
    fn subtree(&mut self) -> Option<(u64, u64, u64)> {
        if self.peek() == Some(b'(') {
            self.i += 1;
            let mut l = 0;
            let mut n = 1;
            let mut d = 0;
            loop {
                let (a, b, c) = self.subtree()?;
                l += a;
                n += b;
                d = d.max(c + 1);
                match self.peek() {
                    Some(b',') => self.i += 1,
                    Some(b')') => {
                        self.i += 1;
                        break;
                    }
                    _ => return None,
                }
            }
            self.name();
            self.length()?;
            Some((l, n, d))
        } else {
            self.name();
            self.length()?;
            Some((1, 0, 0))
        }
    }
}

fn run() {
    let mut s = Vec::new();
    std::io::stdin().read_to_end(&mut s).unwrap();
    let mut out = String::new();
    for line in s.split(|&c| c == b'\n') {
        if line.is_empty() {
            continue;
        }
        let mut p = P { b: line, i: 0, sum: 0 };
        let r = p.subtree();
        match r {
            Some((l, n, d)) if p.peek() == Some(b';') && p.i + 1 == line.len() => {
                out.push_str(&format!(
                    "leaves={} internal={} depth={} length={}.{:03}0\n",
                    l,
                    n,
                    d,
                    p.sum / 1000,
                    p.sum % 1000
                ));
            }
            _ => out.push_str("error\n"),
        }
    }
    std::io::stdout().write_all(out.as_bytes()).unwrap();
}

fn main() {
    let h = std::thread::Builder::new()
        .stack_size(512 * 1024 * 1024)
        .spawn(run)
        .unwrap();
    h.join().unwrap();
}
```