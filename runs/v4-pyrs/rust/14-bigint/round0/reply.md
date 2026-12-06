```rust
use std::cmp::Ordering;
use std::io::*;

const BASE: u64 = 1_000_000_000;

fn trim(v: &mut Vec<u32>) {
    while let Some(&0) = v.last() {
        v.pop();
    }
}

fn cmp_mag(a: &[u32], b: &[u32]) -> Ordering {
    if a.len() != b.len() {
        return a.len().cmp(&b.len());
    }
    for i in (0..a.len()).rev() {
        if a[i] != b[i] {
            return a[i].cmp(&b[i]);
        }
    }
    Ordering::Equal
}

fn add_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
    let n = a.len().max(b.len());
    let mut r = Vec::with_capacity(n + 1);
    let mut c = 0u64;
    for i in 0..n {
        let s = c + *a.get(i).unwrap_or(&0) as u64 + *b.get(i).unwrap_or(&0) as u64;
        r.push((s % BASE) as u32);
        c = s / BASE;
    }
    if c > 0 {
        r.push(c as u32);
    }
    r
}

// a >= b
fn sub_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
    let mut r = Vec::with_capacity(a.len());
    let mut borrow = 0i64;
    for i in 0..a.len() {
        let mut d = a[i] as i64 - borrow - *b.get(i).unwrap_or(&0) as i64;
        if d < 0 {
            d += BASE as i64;
            borrow = 1;
        } else {
            borrow = 0;
        }
        r.push(d as u32);
    }
    trim(&mut r);
    r
}

fn mul_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
    if a.is_empty() || b.is_empty() {
        return vec![];
    }
    let mut r = vec![0u32; a.len() + b.len() + 1];
    for i in 0..a.len() {
        let mut c = 0u64;
        for j in 0..b.len() {
            let cur = r[i + j] as u64 + a[i] as u64 * b[j] as u64 + c;
            r[i + j] = (cur % BASE) as u32;
            c = cur / BASE;
        }
        let mut k = i + b.len();
        while c > 0 {
            let cur = r[k] as u64 + c;
            r[k] = (cur % BASE) as u32;
            c = cur / BASE;
            k += 1;
        }
    }
    trim(&mut r);
    r
}

fn mul_small(a: &[u32], m: u64) -> Vec<u32> {
    let mut r = Vec::with_capacity(a.len() + 1);
    let mut c = 0u64;
    for &x in a {
        let cur = x as u64 * m + c;
        r.push((cur % BASE) as u32);
        c = cur / BASE;
    }
    if c > 0 {
        r.push(c as u32);
    }
    trim(&mut r);
    r
}

fn divmod_mag(a: &[u32], b: &[u32]) -> (Vec<u32>, Vec<u32>) {
    if cmp_mag(a, b) == Ordering::Less {
        return (vec![], a.to_vec());
    }
    let mut q = vec![0u32; a.len()];
    let mut rem: Vec<u32> = vec![];
    for i in (0..a.len()).rev() {
        rem.insert(0, a[i]);
        trim(&mut rem);
        let (mut lo, mut hi) = (0u64, BASE - 1);
        while lo < hi {
            let mid = (lo + hi + 1) / 2;
            if cmp_mag(&mul_small(b, mid), &rem) != Ordering::Greater {
                lo = mid;
            } else {
                hi = mid - 1;
            }
        }
        if lo > 0 {
            rem = sub_mag(&rem, &mul_small(b, lo));
        }
        q[i] = lo as u32;
    }
    trim(&mut q);
    (q, rem)
}

fn parse(s: &str) -> Option<(bool, Vec<u32>)> {
    let (neg, d) = match s.strip_prefix('-') {
        Some(r) => (true, r),
        None => (false, s),
    };
    if d.is_empty() || !d.bytes().all(|c| c.is_ascii_digit()) {
        return None;
    }
    let d = d.trim_start_matches('0').as_bytes();
    let mut v = Vec::new();
    let mut end = d.len();
    while end > 0 {
        let st = end.saturating_sub(9);
        let mut x = 0u32;
        for &c in &d[st..end] {
            x = x * 10 + (c - b'0') as u32;
        }
        v.push(x);
        end = st;
    }
    trim(&mut v);
    let neg = neg && !v.is_empty();
    Some((neg, v))
}

fn to_str(neg: bool, v: &[u32]) -> String {
    if v.is_empty() {
        return "0".to_string();
    }
    let mut s = String::new();
    if neg {
        s.push('-');
    }
    s.push_str(&v[v.len() - 1].to_string());
    for i in (0..v.len() - 1).rev() {
        s.push_str(&format!("{:09}", v[i]));
    }
    s
}

fn signed_add(an: bool, a: &[u32], bn: bool, b: &[u32]) -> (bool, Vec<u32>) {
    if an == bn {
        let r = add_mag(a, b);
        return (an && !r.is_empty(), r);
    }
    match cmp_mag(a, b) {
        Ordering::Equal => (false, vec![]),
        Ordering::Greater => (an, sub_mag(a, b)),
        Ordering::Less => (bn, sub_mag(b, a)),
    }
}

fn main() {
    let mut inp = String::new();
    stdin().read_to_string(&mut inp).unwrap();
    let mut out = String::new();
    let mut err = false;
    for line in inp.lines() {
        let t: Vec<&str> = line.split(' ').filter(|x| !x.is_empty()).collect();
        if t.is_empty() {
            continue;
        }
        let mut e = |m: String, out: &mut String| {
            err = true;
            out.push_str(&m);
            out.push('\n');
        };
        if t.len() != 3 {
            e(format!("error: expected 3 tokens, found {}", t.len()), &mut out);
            continue;
        }
        let a = match parse(t[0]) {
            Some(x) => x,
            None => {
                e(format!("error: bad number {}", t[0]), &mut out);
                continue;
            }
        };
        let op = t[1];
        if !["+", "-", "*", "/", "%", "^", "<", "=", ">"].contains(&op) {
            e(format!("error: bad operator {}", op), &mut out);
            continue;
        }
        let b = match parse(t[2]) {
            Some(x) => x,
            None => {
                e(format!("error: bad number {}", t[2]), &mut out);
                continue;
            }
        };
        if (op == "/" || op == "%") && b.1.is_empty() {
            e("error: division by zero".to_string(), &mut out);
            continue;
        }
        let (an, av) = (a.0, &a.1);
        let (bn, bv) = (b.0, &b.1);
        let res: String = match op {
            "+" => {
                let r = signed_add(an, av, bn, bv);
                to_str(r.0, &r.1)
            }
            "-" => {
                let r = signed_add(an, av, !bn && !bv.is_empty(), bv);
                to_str(r.0, &r.1)
            }
            "*" => {
                let r = mul_mag(av, bv);
                to_str((an != bn) && !r.is_empty(), &r)
            }
            "/" | "%" => {
                let (q, r) = divmod_mag(av, bv);
                if op == "/" {
                    to_str((an != bn) && !q.is_empty(), &q)
                } else {
                    to_str(an && !r.is_empty(), &r)
                }
            }
            "^" => {
                if (bn && !bv.is_empty()) || bv.len() > 1 || (bv.len() == 1 && bv[0] > 9999) {
                    e("error: bad exponent".to_string(), &mut out);
                    continue;
                }
                let mut ex = if bv.is_empty() { 0 } else { bv[0] };
                let odd = ex & 1 == 1;
                let mut result: Vec<u32> = vec![1];
                let mut base = av.clone();
                while ex > 0 {
                    if ex & 1 == 1 {
                        result = mul_mag(&result, &base);
                    }
                    ex >>= 1;
                    if ex > 0 {
                        base = mul_mag(&base, &base);
                    }
                }
                to_str(an && odd && !result.is_empty(), &result)
            }
            _ => {
                let ord = if an != bn {
                    if an { Ordering::Less } else { Ordering::Greater }
                } else {
                    let c = cmp_mag(av, bv);
                    if an { c.reverse() } else { c }
                };
                let r = match op {
                    "<" => ord == Ordering::Less,
                    "=" => ord == Ordering::Equal,
                    _ => ord == Ordering::Greater,
                };
                r.to_string()
            }
        };
        out.push_str(&res);
        out.push('\n');
    }
    stdout().write_all(out.as_bytes()).unwrap();
    if err {
        std::process::exit(1);
    }
}
```