use std::io::*;

fn main() {
    let mut s = String::new();
    stdin().read_to_string(&mut s).unwrap();
    let mut lines = s.split('\n');
    let a: Vec<u8> = lines.next().unwrap_or("").trim_end_matches('\r').bytes().collect();
    let b: Vec<u8> = lines.next().unwrap_or("").trim_end_matches('\r').bytes().collect();
    let n = a.len();
    let m = b.len();
    let w = m + 1;
    let mut d = vec![0usize; (n + 1) * w];
    for i in 0..=n {
        d[i * w] = i;
    }
    for j in 0..=m {
        d[j] = j;
    }
    for i in 1..=n {
        for j in 1..=m {
            let c = if a[i - 1] != b[j - 1] { 1 } else { 0 };
            let v = (d[(i - 1) * w + j - 1] + c)
                .min(d[(i - 1) * w + j] + 1)
                .min(d[i * w + j - 1] + 1);
            d[i * w + j] = v;
        }
    }
    let (mut i, mut j) = (n, m);
    let mut t = Vec::new();
    let mut mid = Vec::new();
    let mut bt = Vec::new();
    while i > 0 || j > 0 {
        if i > 0 && j > 0 {
            let c = if a[i - 1] != b[j - 1] { 1 } else { 0 };
            if d[i * w + j] == d[(i - 1) * w + j - 1] + c {
                t.push(a[i - 1]);
                bt.push(b[j - 1]);
                mid.push(if c == 0 { b'|' } else { b'*' });
                i -= 1;
                j -= 1;
                continue;
            }
        }
        if i > 0 && d[i * w + j] == d[(i - 1) * w + j] + 1 && (j == 0 || d[i * w + j] != d[i * w + j - 1] + 1) {
            t.push(a[i - 1]);
            bt.push(b'-');
            mid.push(b' ');
            i -= 1;
        } else {
            t.push(b'-');
            bt.push(b[j - 1]);
            mid.push(b' ');
            j -= 1;
        }
    }
    t.reverse();
    mid.reverse();
    bt.reverse();
    println!(
        "{}\n{}\n{}\n{}",
        d[n * w + m],
        String::from_utf8(t).unwrap(),
        String::from_utf8(mid).unwrap(),
        String::from_utf8(bt).unwrap()
    );
}
