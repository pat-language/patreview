```rust
use std::io::{self, Read, Write};

struct P<'a> {
    s: &'a [u8],
    pos: usize,
    leaves: u64,
    internal: u64,
    len: u128, // thousandths
}

impl<'a> P<'a> {
    fn name_len(&mut self) -> Option<()> {
        while self.pos < self.s.len() {
            let c = self.s[self.pos];
            if c.is_ascii_alphanumeric() || c == b'_' {
                self.pos += 1;
            } else {
                break;
            }
        }
        // optional length
        if self.pos < self.s.len() && self.s[self.pos] == b':' {
            self.pos += 1;
            let mut ip: u128 = 0;
            let st = self.pos;
            while self.pos < self.s.len() && self.s[self.pos].is_ascii_digit() {
                ip = ip.wrapping_mul(10).wrapping_add((self.s[self.pos] - b'0') as u128);
                self.pos += 1;
            }
            if self.pos == st {
                return None;
            }
            let mut frac: u128 = 0;
            if self.pos < self.s.len() && self.s[self.pos] == b'.' {
                self.pos += 1;
                let st = self.pos;
                let mut n = 0;
                while self.pos < self.s.len() && self.s[self.pos].is_ascii_digit() {
                    if n < 3 {
                        frac = frac * 10 + (self.s[self.pos] - b'0') as u128;
                        n += 1;
                    }
                    self.pos += 1;
                }
                if self.pos == st {
                    return None;
                }
                while n < 3 {
                    frac *= 10;
                    n += 1;
                }
            }
            self.len = self.len.wrapping_add(ip.wrapping_mul(1000)).wrapping_add(frac);
        }
        Some(())
    }

    fn subtree(&mut self) -> Option<u64> {
        if self.pos < self.s.len() && self.s[self.pos] == b'(' {
            self.pos += 1;
            let mut maxd = 0;
            loop {
                let d = self.subtree()?;
                if d > maxd {
                    maxd = d;
                }
                if self.pos >= self.s.len() {
                    return None;
                }
                match self.s[self.pos] {
                    b',' => {
                        self.pos += 1;
                    }
                    b')' => {
                        self.pos += 1;
                        break;
                    }
                    _ => return None,
                }
            }
            self.internal += 1;
            self.name_len()?;
            Some(maxd + 1)
        } else {
            self.leaves += 1;
            self.name_len()?;
            Some(0)
        }
    }
}

fn main() {
    let mut inp = Vec::new();
    io::stdin().read_to_end(&mut inp).unwrap();
    let mut out = String::new();
    for line in inp.split(|&b| b == b'\n') {
        if line.is_empty() {
            continue;
        }
        let mut p = P { s: line, pos: 0, leaves: 0, internal: 0, len: 0 };
        let r = match p.subtree() {
            Some(d) if p.pos + 1 == line.len() && line[p.pos] == b';' => Some(d),
            _ => None,
        };
        match r {
            Some(d) => out.push_str(&format!(
                "leaves={} internal={} depth={} length={}.{:03}0\n",
                p.leaves,
                p.internal,
                d,
                p.len / 1000,
                p.len % 1000
            )),
            None => out.push_str("error\n"),
        }
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}
```